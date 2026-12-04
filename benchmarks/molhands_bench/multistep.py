"""Frozen two- and three-step molecular editing tasks.

These tasks exercise candidate-ID chaining across independent typed operations.
They deliberately stay within the RDKit-only core so the task file can be
replayed without optional chemistry backends.
"""

from __future__ import annotations

import hashlib
import json
import tempfile
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from molhands import MolHands
from molhands.errors import InvalidStructureError, MolHandsError
from molhands.models import CandidateRecord

from .models import OracleSpec, Task, TaskStep
from .tasks import load_tasks


@dataclass(frozen=True)
class StepSpec:
    operation: str
    arguments: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class MultiStepCase:
    slug: str
    parent_smiles: str
    steps: tuple[StepSpec, ...]
    tags: tuple[str, ...] = ()


MULTISTEP_CASES = (
    MultiStepCase(
        "benzene-two-nitrogens",
        "c1ccccc1",
        (
            StepSpec(
                "mutate_atom",
                {
                    "atom_selector": {"element": "C", "in_ring": True},
                    "new_element": "N",
                },
            ),
            StepSpec(
                "mutate_atom",
                {
                    "atom_selector": {"element": "C", "in_ring": True},
                    "new_element": "N",
                },
            ),
        ),
        ("heterocycle",),
    ),
    MultiStepCase(
        "benzene-three-nitrogens",
        "c1ccccc1",
        (
            StepSpec(
                "mutate_atom",
                {
                    "atom_selector": {"element": "C", "in_ring": True},
                    "new_element": "N",
                },
            ),
            StepSpec(
                "mutate_atom",
                {
                    "atom_selector": {"element": "C", "in_ring": True},
                    "new_element": "N",
                },
            ),
            StepSpec(
                "mutate_atom",
                {
                    "atom_selector": {"element": "C", "in_ring": True},
                    "new_element": "N",
                },
            ),
        ),
        ("heterocycle",),
    ),
    MultiStepCase(
        "toluene-substituent-to-phenol",
        "Cc1ccccc1",
        (
            StepSpec(
                "replace_substructure",
                {
                    "old_smarts": "[CH3]",
                    "new_fragment_smiles": "N",
                    "replace_all": False,
                },
            ),
            StepSpec(
                "replace_substructure",
                {
                    "old_smarts": "[NX3H2]",
                    "new_fragment_smiles": "O",
                    "replace_all": False,
                },
            ),
        ),
        ("functional-group",),
    ),
    MultiStepCase(
        "ethanol-to-fluoroethane",
        "CCO",
        (
            StepSpec(
                "mutate_atom",
                {
                    "atom_selector": {"element": "O"},
                    "new_element": "N",
                },
            ),
            StepSpec(
                "replace_substructure",
                {
                    "old_smarts": "[NX3H2]",
                    "new_fragment_smiles": "F",
                    "replace_all": False,
                },
            ),
        ),
        ("functional-group", "heteroatom"),
    ),
    MultiStepCase(
        "ethylamine-to-chloroethane",
        "CCN",
        (
            StepSpec(
                "mutate_atom",
                {
                    "atom_selector": {"element": "N"},
                    "new_element": "O",
                },
            ),
            StepSpec(
                "replace_substructure",
                {
                    "old_smarts": "[OX2H1]",
                    "new_fragment_smiles": "Cl",
                    "replace_all": False,
                },
            ),
        ),
        ("functional-group", "heteroatom"),
    ),
    MultiStepCase(
        "chiral-r-invert-then-chlorinate",
        "C[C@H](O)F",
        (
            StepSpec(
                "invert_atom_stereocenter",
                {"atom_selector": {"cip_code": "R"}},
            ),
            StepSpec(
                "replace_substructure",
                {
                    "old_smarts": "[F]",
                    "new_fragment_smiles": "Cl",
                    "replace_all": False,
                },
            ),
        ),
        ("stereochemistry", "functional-group"),
    ),
    MultiStepCase(
        "chiral-s-set-r-then-chlorinate",
        "C[C@@H](O)F",
        (
            StepSpec(
                "set_atom_stereocenter",
                {
                    "atom_selector": {"cip_code": "S"},
                    "configuration": "R",
                },
            ),
            StepSpec(
                "replace_substructure",
                {
                    "old_smarts": "[F]",
                    "new_fragment_smiles": "Cl",
                    "replace_all": False,
                },
            ),
        ),
        ("stereochemistry", "functional-group"),
    ),
    MultiStepCase(
        "chiral-r-clear-then-thio",
        "C[C@H](O)F",
        (
            StepSpec(
                "clear_atom_stereocenter",
                {"atom_selector": {"cip_code": "R"}},
            ),
            StepSpec(
                "mutate_atom",
                {
                    "atom_selector": {"element": "O"},
                    "new_element": "S",
                },
            ),
        ),
        ("stereochemistry", "heteroatom"),
    ),
    MultiStepCase(
        "chiral-r-set-s-clear-chlorinate",
        "C[C@H](O)F",
        (
            StepSpec(
                "set_atom_stereocenter",
                {
                    "atom_selector": {"cip_code": "R"},
                    "configuration": "S",
                },
            ),
            StepSpec(
                "clear_atom_stereocenter",
                {"atom_selector": {"cip_code": "S"}},
            ),
            StepSpec(
                "replace_substructure",
                {
                    "old_smarts": "[F]",
                    "new_fragment_smiles": "Cl",
                    "replace_all": False,
                },
            ),
        ),
        ("stereochemistry", "functional-group"),
    ),
    MultiStepCase(
        "chiral-r-invert-then-thio",
        "C[C@H](O)F",
        (
            StepSpec(
                "invert_atom_stereocenter",
                {"atom_selector": {"cip_code": "R"}},
            ),
            StepSpec(
                "mutate_atom",
                {
                    "atom_selector": {"element": "O"},
                    "new_element": "S",
                },
            ),
        ),
        ("stereochemistry", "heteroatom"),
    ),
    MultiStepCase(
        "chiral-r-invert-then-fluorine-to-chlorine",
        "C[C@H](O)F",
        (
            StepSpec(
                "invert_atom_stereocenter",
                {"atom_selector": {"cip_code": "R"}},
            ),
            StepSpec(
                "mutate_atom",
                {
                    "atom_selector": {"element": "F"},
                    "new_element": "Cl",
                },
            ),
        ),
        ("stereochemistry", "heteroatom"),
    ),
    MultiStepCase(
        "chiral-amino-invert-chlorinate",
        "C[C@@H](N)Cl",
        (
            StepSpec(
                "invert_atom_stereocenter",
                {"atom_selector": {"cip_code": "S"}},
            ),
            StepSpec(
                "replace_substructure",
                {
                    "old_smarts": "[Cl]",
                    "new_fragment_smiles": "F",
                    "replace_all": False,
                },
            ),
        ),
        ("stereochemistry", "functional-group"),
    ),
    MultiStepCase(
        "chiral-amino-clear-oxygen-chlorinate",
        "C[C@@H](N)Cl",
        (
            StepSpec(
                "clear_atom_stereocenter",
                {"atom_selector": {"cip_code": "S"}},
            ),
            StepSpec(
                "mutate_atom",
                {
                    "atom_selector": {"element": "N"},
                    "new_element": "O",
                },
            ),
            StepSpec(
                "replace_substructure",
                {
                    "old_smarts": "[Cl]",
                    "new_fragment_smiles": "F",
                    "replace_all": False,
                },
            ),
        ),
        ("stereochemistry", "functional-group"),
    ),
    MultiStepCase(
        "pyridine-two-nitrogens",
        "c1ccncc1",
        (
            StepSpec(
                "mutate_atom",
                {
                    "atom_selector": {"element": "C", "in_ring": True},
                    "new_element": "N",
                },
            ),
            StepSpec(
                "mutate_atom",
                {
                    "atom_selector": {"element": "C", "in_ring": True},
                    "new_element": "N",
                },
            ),
        ),
        ("heterocycle",),
    ),
    MultiStepCase(
        "pyridine-three-nitrogens",
        "c1ccncc1",
        (
            StepSpec(
                "mutate_atom",
                {
                    "atom_selector": {"element": "C", "in_ring": True},
                    "new_element": "N",
                },
            ),
            StepSpec(
                "mutate_atom",
                {
                    "atom_selector": {"element": "C", "in_ring": True},
                    "new_element": "N",
                },
            ),
            StepSpec(
                "mutate_atom",
                {
                    "atom_selector": {"element": "C", "in_ring": True},
                    "new_element": "N",
                },
            ),
        ),
        ("heterocycle",),
    ),
)


def _select_atom(editor: MolHands, candidate_id: str, selector: dict[str, Any]) -> int:
    atoms = editor.inspect_candidate(candidate_id)["structure"]["atoms"]
    matches = []
    for atom in atoms:
        if "element" in selector and atom["element"] != selector["element"]:
            continue
        if "in_ring" in selector and atom["in_ring"] != selector["in_ring"]:
            continue
        if "degree" in selector and atom["degree"] != selector["degree"]:
            continue
        if "cip_code" in selector and atom["cip_code"] != selector["cip_code"]:
            continue
        matches.append(int(atom["atom_index"]))
    if not matches:
        raise InvalidStructureError(f"no atom matches selector {selector}")
    return matches[0]


def _resolve_arguments(
    editor: MolHands,
    candidate: CandidateRecord,
    spec: StepSpec,
) -> dict[str, Any]:
    arguments = dict(spec.arguments)
    selector = arguments.pop("atom_selector", None)
    if selector is not None:
        arguments["atom_index"] = _select_atom(
            editor,
            candidate.candidate_id,
            dict(selector),
        )
    return arguments


def _step_instruction(operation: str, arguments: dict[str, Any]) -> str:
    if operation == "mutate_atom":
        return (
            f"将原子索引 {arguments['atom_index']} 的元素改为 "
            f"{arguments['new_element']}"
        )
    if operation == "invert_atom_stereocenter":
        return f"翻转原子索引 {arguments['atom_index']} 的四配位手性中心"
    if operation == "set_atom_stereocenter":
        return (
            f"将原子索引 {arguments['atom_index']} 设置为 "
            f"{arguments['configuration']} 构型"
        )
    if operation == "clear_atom_stereocenter":
        return f"清除原子索引 {arguments['atom_index']} 的手性标记"
    if operation == "replace_substructure":
        return (
            f"将一个匹配 {arguments['old_smarts']} 的子结构替换为 "
            f"{arguments['new_fragment_smiles']}"
        )
    raise ValueError(f"unsupported multistep operation: {operation}")


def _execute_step(
    editor: MolHands,
    candidate: CandidateRecord,
    operation: str,
    arguments: dict[str, Any],
) -> CandidateRecord:
    values = dict(arguments)
    if operation == "mutate_atom":
        values["new_element"] = values.get("new_element")
    result = getattr(editor, operation)(
        candidate.candidate_id,
        **values,
    )
    candidates = result if isinstance(result, list) else [result]
    if not candidates:
        raise InvalidStructureError(f"{operation} returned no candidates")
    return candidates[0]


def generate_multistep_tasks() -> list[Task]:
    tasks: list[Task] = []
    for case in MULTISTEP_CASES:
        with tempfile.TemporaryDirectory(
            prefix=f"molhands-multistep-{case.slug}-"
        ) as workdir:
            editor = MolHands(
                profile="general",
                state_dir=Path(workdir),
                enforce_profile=False,
            )
            parent = editor.register_reference(
                case.parent_smiles,
                label=f"multistep:parent:{case.slug}",
            )
            current = parent
            task_steps: list[TaskStep] = []
            for spec in case.steps:
                arguments = _resolve_arguments(editor, current, spec)
                try:
                    current = _execute_step(
                        editor,
                        current,
                        spec.operation,
                        arguments,
                    )
                except MolHandsError as exc:
                    raise RuntimeError(
                        f"{case.slug}: {spec.operation} failed: {exc}"
                    ) from exc
                task_steps.append(
                    TaskStep(
                        instruction=_step_instruction(spec.operation, arguments),
                        operation=spec.operation,
                        operation_arguments=arguments,
                        expected_smiles=[current.canonical_smiles],
                    )
                )

        if current.canonical_smiles == parent.canonical_smiles:
            raise RuntimeError(f"{case.slug}: multistep task returns the parent unchanged")
        instruction = f"从 {parent.canonical_smiles} 开始，先" + task_steps[0].instruction
        for step in task_steps[1:]:
            instruction += "，再" + step.instruction
        instruction += "。每一步都必须使用上一步返回的 candidate_id。"
        tasks.append(
            Task(
                task_id=f"multistep-{case.slug}",
                family="multistep",
                difficulty="hard",
                split="test",
                instruction=instruction,
                parent_smiles=[parent.canonical_smiles],
                operation=task_steps[-1].operation,
                operation_arguments=task_steps[-1].operation_arguments,
                steps=task_steps,
                oracle=OracleSpec(
                    kind="exact",
                    expected_smiles=[current.canonical_smiles],
                ),
                tags=[
                    "multistep",
                    f"steps:{len(task_steps)}",
                    *case.tags,
                ],
                source="molhands-multistep-v1",
            )
        )
    audit_multistep_tasks(tasks)
    return tasks


def execute_multistep_task(
    task: Task,
    editor: MolHands,
    parent: CandidateRecord,
) -> CandidateRecord:
    if not 2 <= len(task.steps) <= 3:
        raise ValueError("multistep task must contain two or three steps")
    current = parent
    for step in task.steps:
        values = dict(step.operation_arguments)
        current = _execute_step(editor, current, step.operation, values)
        if step.expected_smiles and current.canonical_smiles not in step.expected_smiles:
            raise ValueError(
                f"{task.task_id}: step {step.operation} produced "
                f"{current.canonical_smiles}, expected {step.expected_smiles}"
            )
    return current


def audit_multistep_tasks(tasks: list[Task]) -> dict[str, Any]:
    if not 12 <= len(tasks) <= 18:
        raise ValueError(f"multistep split has {len(tasks)} tasks, expected 12-18")
    if len({task.task_id for task in tasks}) != len(tasks):
        raise ValueError("multistep task IDs are not unique")
    if any(task.family != "multistep" for task in tasks):
        raise ValueError("multistep split contains a non-multistep task")
    if any(not 2 <= len(task.steps) <= 3 for task in tasks):
        raise ValueError("every multistep task must contain two or three steps")
    if len({task.instruction for task in tasks}) != len(tasks):
        raise ValueError("multistep task instructions are not unique")

    for task in tasks:
        with tempfile.TemporaryDirectory(
            prefix=f"molhands-multistep-audit-{task.task_id}-"
        ) as workdir:
            editor = MolHands(
                profile="general",
                state_dir=Path(workdir),
                enforce_profile=False,
            )
            parent = editor.register_reference(
                task.parent_smiles[0],
                label=f"multistep:audit:{task.task_id}",
            )
            final = execute_multistep_task(task, editor, parent)
            if final.canonical_smiles not in task.oracle.expected_smiles:
                raise ValueError(f"{task.task_id}: final structure does not match oracle")

    return {
        "tasks": len(tasks),
        "two_step": sum(len(task.steps) == 2 for task in tasks),
        "three_step": sum(len(task.steps) == 3 for task in tasks),
        "operations": sorted(
            {
                step.operation
                for task in tasks
                for step in task.steps
            }
        ),
    }


DEFAULT_MULTISTEP_TASK_PATH = (
    Path(__file__).with_name("data") / "test_multistep_tasks.jsonl"
)
DEFAULT_MULTISTEP_LOCK_PATH = (
    Path(__file__).with_name("data") / "test_multistep_tasks.lock.json"
)


def multistep_task_sha256(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest().lower()


def write_multistep_tasks(
    path: str | Path = DEFAULT_MULTISTEP_TASK_PATH,
    *,
    lock_path: str | Path = DEFAULT_MULTISTEP_LOCK_PATH,
    force: bool = False,
) -> dict[str, Any]:
    destination = Path(path)
    lock_destination = Path(lock_path)
    if destination.exists() and not force:
        raise FileExistsError(f"multistep task file already exists: {destination}")
    tasks = generate_multistep_tasks()
    audit = audit_multistep_tasks(tasks)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        "".join(task.model_dump_json() + "\n" for task in tasks),
        encoding="utf-8",
    )
    lock = {
        "schema_version": "molhands-multistep-lock.v1",
        "created_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "task_file": destination.name,
        "sha256": multistep_task_sha256(destination),
        "tasks": audit["tasks"],
        "two_step": audit["two_step"],
        "three_step": audit["three_step"],
        "operations": audit["operations"],
    }
    lock_destination.write_text(
        json.dumps(lock, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return lock


def verify_multistep_tasks(
    path: str | Path = DEFAULT_MULTISTEP_TASK_PATH,
    *,
    lock_path: str | Path = DEFAULT_MULTISTEP_LOCK_PATH,
) -> dict[str, Any]:
    tasks = load_tasks(path)
    audit = audit_multistep_tasks(tasks)
    lock = json.loads(Path(lock_path).read_text(encoding="utf-8"))
    actual = multistep_task_sha256(path)
    if actual != lock["sha256"]:
        raise ValueError(
            f"multistep task hash changed: expected {lock['sha256']}, got {actual}"
        )
    if int(lock["tasks"]) != len(tasks):
        raise ValueError("multistep lock task count does not match the task file")
    return {**audit, "sha256": actual}
