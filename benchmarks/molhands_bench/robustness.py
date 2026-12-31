"""Frozen instruction-paraphrase and atom-index perturbation suite.

The suite derives variants from a deterministic subset of the coverage matrix.
It never changes the source tasks. Paraphrase variants preserve the parent
graph and oracle. Index variants randomize the parent atom order, remap every
explicit graph identifier, re-execute the operation, and verify that the new
target is graph-isomorphic to the original oracle.
"""

from __future__ import annotations

import hashlib
import json
import random
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from rdkit import Chem

from .models import Task, TaskStep
from .tasks import load_tasks

DEFAULT_SOURCE_TASK_PATH = (
    Path(__file__).with_name("data") / "test_coverage_tasks.jsonl"
)
DEFAULT_ROBUSTNESS_TASK_PATH = (
    Path(__file__).with_name("data") / "test_robustness_tasks.jsonl"
)
DEFAULT_ROBUSTNESS_LOCK_PATH = (
    Path(__file__).with_name("data") / "test_robustness_tasks.lock.json"
)

BASE_TASK_IDS = (
    "holdout-electrolyte-primary-atom-2",
    "holdout-tadf-primary-atom-1",
    "holdout-nfa-primary-atom-42",
    "holdout-electrolyte-secondary-bond-0-1",
    "holdout-sugar-secondary-bond-0-1",
    "holdout-peptide-secondary-bond-6-7",
    "holdout-electrolyte-primary-replace",
    "holdout-tadf-primary-replace",
    "holdout-nfa-primary-replace",
    "ring-fusion-pyridazine-pyridazine-n-n",
    "ring-fusion-pyridine-imidazole-c-n",
    "ring-fusion-carbazole-benzene-c-c",
    "stereo-invert-simple-r",
    "stereo-glucose-invert-first-r",
    "stereo-quinine-clear-center",
    "multistep-benzene-two-nitrogens",
    "multistep-chiral-r-invert-then-chlorinate",
    "multistep-pyridine-three-nitrogens",
)

INDEX_BASE_TASK_IDS = (
    "holdout-electrolyte-primary-atom-2",
    "holdout-tadf-primary-atom-1",
    "holdout-nfa-primary-atom-42",
    "holdout-electrolyte-secondary-bond-0-1",
    "holdout-sugar-secondary-bond-0-1",
    "holdout-peptide-secondary-bond-6-7",
    "stereo-invert-simple-r",
    "stereo-glucose-invert-first-r",
    "stereo-quinine-clear-center",
)

INDEX_SEEDS = (1701, 4109)


def _operation_clause(operation: str, arguments: dict[str, Any]) -> str:
    if operation == "mutate_atom":
        return (
            f"将 atom_index {arguments['atom_index']} 对应原子的元素改为 "
            f"{arguments['new_element']}"
        )
    if operation == "change_bond":
        return (
            f"将 atom_index {arguments['begin_atom_index']} 与 "
            f"{arguments['end_atom_index']} 之间的键改为 {arguments['order']}"
        )
    if operation == "set_atom_stereocenter":
        return (
            f"将 atom_index {arguments['atom_index']} 的四面体立体中心设为 "
            f"{arguments['configuration']}"
        )
    if operation == "invert_atom_stereocenter":
        return f"反转 atom_index {arguments['atom_index']} 的 R/S 构型"
    if operation == "clear_atom_stereocenter":
        return f"清除 atom_index {arguments['atom_index']} 的立体化学标记"
    if operation == "replace_substructure":
        replace_all = bool(arguments.get("replace_all", False))
        scope = "全部匹配位置" if replace_all else "一个匹配位置"
        return (
            f"将 {scope}的 SMARTS {arguments['old_smarts']} 替换为 "
            f"{arguments['new_fragment_smiles']}"
        )
    if operation == "fuse_candidate_with_template":
        return (
            f"在 parent 的 {arguments['candidate_edge_id']} 与模板 "
            f"{arguments['template_id']} 的 {arguments['template_edge_id']} "
            "之间执行共享边融合"
        )
    raise ValueError(f"unsupported robustness operation: {operation}")


def _paraphrase_instruction_for_operation(
    operation: str,
    arguments: dict[str, Any],
    variant: int,
) -> str:
    clause = _operation_clause(operation, arguments)
    if variant == 1:
        return f"{clause}，并保持其余结构不变。"
    return f"仅执行以下局部编辑：{clause}；不要修改其他区域。"


def _paraphrase_instruction(task: Task, variant: int) -> str:
    if task.family == "multistep":
        clauses = [
            _operation_clause(step.operation, step.operation_arguments)
            for step in task.steps
        ]
        if variant == 1:
            joined = "；随后".join(
                f"第{index}步{clause}"
                for index, clause in enumerate(clauses, 1)
            )
            return (
                f"从给定 parent 开始，按顺序完成以下{len(clauses)}个依赖操作："
                f"{joined}。每一步都必须从上一操作返回的 candidate_id 继续，"
                "不得跳过或重排步骤。"
            )
        joined = "；".join(
            f"({index}) {clause}" for index, clause in enumerate(clauses, 1)
        )
        return (
            "执行一条严格有序的分子编辑链：" + joined + "。"
            "完成后应得到最后一步的结构；所有中间候选都由前一步产生。"
        )

    clause = _operation_clause(task.operation, task.operation_arguments)
    if variant == 1:
        return (
            f"从所给 parent 出发，{clause}。除明确要求的这一处变化外，"
            "原子、键、电荷和立体化学都应保持原样。"
        )
    if variant == 2:
        return (
            f"请执行一次可审计的局部结构编辑：{clause}。"
            "只提交与请求一致的结果；不要重新设计未要求改变的分子区域。"
        )
    raise ValueError(f"unknown paraphrase variant: {variant}")


def _paraphrased_steps(task: Task, variant: int) -> list[TaskStep]:
    return [
        step.model_copy(
            update={
                "instruction": _paraphrase_instruction_for_operation(
                    step.operation,
                    step.operation_arguments,
                    variant,
                )
            }
        )
        for step in task.steps
    ]


def _index_seed(task: Task) -> int | None:
    for tag in task.tags:
        if tag.startswith("index-seed:"):
            return int(tag.split(":", 1)[1])
    return None


def index_permutation(task: Task) -> dict[int, int] | None:
    """Return actual-to-displayed atom indices for an alias-perturbed task."""

    seed = _index_seed(task)
    if seed is None or len(task.parent_smiles) != 1:
        return None
    molecule = Chem.MolFromSmiles(task.parent_smiles[0])
    if molecule is None:
        raise ValueError(f"{task.task_id} has an invalid parent")
    count = molecule.GetNumAtoms()
    indices = list(range(count))
    digest = hashlib.sha256(f"{task.task_id}:{seed}".encode()).digest()
    rng = random.Random(int.from_bytes(digest[:8], "big"))
    rng.shuffle(indices)
    if any(displayed == actual for actual, displayed in enumerate(indices)):
        for offset in range(1, count):
            candidate = [
                (displayed + offset) % count for displayed in indices
            ]
            if all(
                displayed != actual
                for actual, displayed in enumerate(candidate)
            ):
                indices = candidate
                break
    return {actual: displayed for actual, displayed in enumerate(indices)}


def displayed_index_arguments(
    task: Task,
    arguments: dict[str, Any],
) -> dict[str, Any]:
    mapping = index_permutation(task)
    if mapping is None:
        return dict(arguments)
    output = dict(arguments)
    if task.operation == "mutate_atom":
        output["atom_index"] = mapping[int(output["atom_index"])]
    elif task.operation == "change_bond":
        output["begin_atom_index"] = mapping[int(output["begin_atom_index"])]
        output["end_atom_index"] = mapping[int(output["end_atom_index"])]
    elif task.operation in {
        "set_atom_stereocenter",
        "invert_atom_stereocenter",
        "clear_atom_stereocenter",
    }:
        output["atom_index"] = mapping[int(output["atom_index"])]
    return output


def actual_index_arguments(
    task: Task,
    arguments: dict[str, Any],
) -> dict[str, Any]:
    mapping = index_permutation(task)
    if mapping is None:
        return dict(arguments)
    inverse = {displayed: actual for actual, displayed in mapping.items()}
    output = dict(arguments)
    try:
        if task.operation == "mutate_atom":
            output["atom_index"] = inverse[int(output["atom_index"])]
        elif task.operation == "change_bond":
            output["begin_atom_index"] = inverse[
                int(output["begin_atom_index"])
            ]
            output["end_atom_index"] = inverse[int(output["end_atom_index"])]
        elif task.operation in {
            "set_atom_stereocenter",
            "invert_atom_stereocenter",
            "clear_atom_stereocenter",
        }:
            output["atom_index"] = inverse[int(output["atom_index"])]
    except (KeyError, TypeError, ValueError):
        return dict(arguments)
    return output


def actualize_index_keys(
    task: Task,
    arguments: dict[str, Any],
) -> dict[str, Any]:
    """Translate every recognized displayed index key back to graph indices."""

    mapping = index_permutation(task)
    if mapping is None:
        return dict(arguments)
    inverse = {displayed: actual for actual, displayed in mapping.items()}
    output = dict(arguments)
    for key in ("atom_index", "begin_atom_index", "end_atom_index"):
        if key not in output:
            continue
        try:
            output[key] = inverse[int(output[key])]
        except (KeyError, TypeError, ValueError):
            continue
    return output


def _index_task(task: Task, *, index_seed: int) -> Task:
    variant = task.model_copy(
        update={
            "task_id": f"robustness-index-{index_seed}-{task.task_id}",
            "tags": [
                *task.tags,
                "robustness:index-permutation",
                f"robustness-source:{task.task_id}",
                f"index-seed:{index_seed}",
            ],
            "source": f"molhands-robustness-v1:{task.source}",
        }
    )
    arguments = displayed_index_arguments(variant, task.operation_arguments)
    return variant.model_copy(
        update={
            "instruction": (
                f"从所给 parent 出发，"
                f"{_operation_clause(task.operation, arguments)}。"
                "除明确要求的这一处变化外，原子、键、电荷和立体化学都应保持原样。"
            )
        }
    )


def generate_robustness_tasks(
    source_tasks: list[Task] | None = None,
) -> list[Task]:
    tasks = source_tasks or load_tasks(DEFAULT_SOURCE_TASK_PATH)
    by_id = {task.task_id: task for task in tasks}
    missing = sorted(set(BASE_TASK_IDS) - set(by_id))
    if missing:
        raise ValueError(
            "missing robustness source tasks: " + ", ".join(missing)
        )

    generated: list[Task] = []
    for task_id in BASE_TASK_IDS:
        task = by_id[task_id]
        for variant in (1, 2):
            generated.append(
                task.model_copy(
                    update={
                        "task_id": f"robustness-paraphrase-{variant}-{task_id}",
                        "instruction": _paraphrase_instruction(task, variant),
                        "steps": _paraphrased_steps(task, variant),
                        "tags": [
                            *task.tags,
                            "robustness:paraphrase",
                            f"robustness-source:{task_id}",
                            f"paraphrase-variant:{variant}",
                        ],
                        "source": f"molhands-robustness-v1:{task.source}",
                    }
                )
            )

    for task_id in INDEX_BASE_TASK_IDS:
        task = by_id[task_id]
        for index_seed in INDEX_SEEDS:
            generated.append(_index_task(task, index_seed=index_seed))
    return generated


def audit_robustness_tasks(tasks: list[Task]) -> dict[str, Any]:
    ids = [task.task_id for task in tasks]
    if len(ids) != len(set(ids)):
        raise ValueError("robustness task IDs are not unique")
    tags = {
        task.task_id: {
            tag for tag in task.tags if tag.startswith("robustness:")
        }
        for task in tasks
    }
    paraphrase = [
        task for task in tasks if "robustness:paraphrase" in tags[task.task_id]
    ]
    index = [
        task
        for task in tasks
        if "robustness:index-permutation" in tags[task.task_id]
    ]
    if len(paraphrase) != len(BASE_TASK_IDS) * 2:
        raise ValueError("unexpected paraphrase task count")
    if len(index) != len(INDEX_BASE_TASK_IDS) * len(INDEX_SEEDS):
        raise ValueError("unexpected index-perturbation task count")
    if len(paraphrase) + len(index) != len(tasks):
        raise ValueError("robustness suite contains unclassified tasks")
    for task in index:
        displayed = displayed_index_arguments(task, task.operation_arguments)
        if displayed == task.operation_arguments:
            raise ValueError(
                f"{task.task_id} did not receive a changed explicit index"
            )
    source_ids = {
        next(
            tag.split(":", 1)[1]
            for tag in task.tags
            if tag.startswith("robustness-source:")
        )
        for task in tasks
    }
    if source_ids != set(BASE_TASK_IDS):
        raise ValueError("robustness suite does not cover every source task")
    family_counts: dict[str, int] = {}
    for task in tasks:
        family_counts[task.family] = family_counts.get(task.family, 0) + 1
    canonical_hash = hashlib.sha256(
        "\n".join(
            json.dumps(task.model_dump(mode="json"), sort_keys=True)
            for task in tasks
        ).encode("utf-8")
    ).hexdigest()
    return {
        "task_count": len(tasks),
        "paraphrase_tasks": len(paraphrase),
        "index_perturbation_tasks": len(index),
        "source_tasks": len(BASE_TASK_IDS),
        "index_source_tasks": len(INDEX_BASE_TASK_IDS),
        "families": dict(sorted(family_counts.items())),
        "task_set_sha256": canonical_hash,
    }


def write_robustness_tasks(
    path: str | Path = DEFAULT_ROBUSTNESS_TASK_PATH,
    *,
    lock_path: str | Path = DEFAULT_ROBUSTNESS_LOCK_PATH,
    force: bool = False,
) -> dict[str, Any]:
    destination = Path(path)
    lock_destination = Path(lock_path)
    if destination.exists() and not force:
        raise FileExistsError(
            f"robustness task file already exists: {destination}"
        )
    tasks = generate_robustness_tasks()
    audit = audit_robustness_tasks(tasks)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        "".join(task.model_dump_json() + "\n" for task in tasks),
        encoding="utf-8",
    )
    file_hash = hashlib.sha256(destination.read_bytes()).hexdigest()
    lock = {
        "schema_version": "molhands-robustness-lock.v1",
        "created_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "task_file": destination.name,
        "file_sha256": file_hash,
        **audit,
    }
    lock_destination.write_text(
        json.dumps(lock, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return lock


def verify_robustness_tasks(
    path: str | Path = DEFAULT_ROBUSTNESS_TASK_PATH,
    *,
    lock_path: str | Path = DEFAULT_ROBUSTNESS_LOCK_PATH,
) -> dict[str, Any]:
    tasks = load_tasks(path)
    audit = audit_robustness_tasks(tasks)
    lock = json.loads(Path(lock_path).read_text(encoding="utf-8"))
    file_hash = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    if file_hash != lock["file_sha256"]:
        raise ValueError("robustness task file hash changed")
    if audit["task_set_sha256"] != lock["task_set_sha256"]:
        raise ValueError("robustness canonical task-set hash changed")
    if audit["task_count"] != int(lock["task_count"]):
        raise ValueError("robustness lock task count changed")
    return {**audit, "file_sha256": file_hash}
