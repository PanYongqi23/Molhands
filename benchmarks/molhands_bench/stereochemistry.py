"""Frozen hidden set for tetrahedral stereochemistry editing."""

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

from .models import OracleSpec, Task
from .tasks import load_tasks


@dataclass(frozen=True)
class StereoCase:
    slug: str
    parent_smiles: str
    operation: str
    selector: dict[str, Any] = field(default_factory=dict)
    configuration: str | None = None
    expected_error: str | None = None
    tags: tuple[str, ...] = ()


STEREO_CASES = (
    StereoCase(
        "invert-simple-r",
        "C[C@H](O)F",
        "invert_atom_stereocenter",
        {"cip_code": "R"},
        tags=("single-center",),
    ),
    StereoCase(
        "invert-simple-s",
        "C[C@@H](O)F",
        "invert_atom_stereocenter",
        {"cip_code": "S"},
        tags=("single-center",),
    ),
    StereoCase(
        "assign-unassigned-r",
        "CC(Cl)Br",
        "set_atom_stereocenter",
        {"potential_stereocenter": True, "stereocenter": False},
        configuration="R",
        tags=("unassigned-center",),
    ),
    StereoCase(
        "assign-unassigned-s",
        "CC(Cl)Br",
        "set_atom_stereocenter",
        {"potential_stereocenter": True, "stereocenter": False},
        configuration="S",
        tags=("unassigned-center",),
    ),
    StereoCase(
        "clear-simple-r",
        "C[C@H](O)F",
        "clear_atom_stereocenter",
        {"cip_code": "R"},
        tags=("single-center",),
    ),
    StereoCase(
        "amino-s-to-r",
        "C[C@@H](N)Cl",
        "set_atom_stereocenter",
        {"cip_code": "S"},
        configuration="R",
        tags=("single-center",),
    ),
    StereoCase(
        "glucose-invert-first-r",
        "C([C@@H]1[C@H]([C@@H]([C@H](C(O1)O)O)O)O)O",
        "invert_atom_stereocenter",
        {"cip_code": "R", "occurrence": 0},
        tags=("multi-center", "real-molecule"),
    ),
    StereoCase(
        "glucose-invert-second-r",
        "C([C@@H]1[C@H]([C@@H]([C@H](C(O1)O)O)O)O)O",
        "invert_atom_stereocenter",
        {"cip_code": "R", "occurrence": 1},
        tags=("multi-center", "real-molecule"),
    ),
    StereoCase(
        "quinine-clear-center",
        "COC1=CC2=C(C=CN=C2C=C1)[C@H]([C@@H]3C[C@@H]4CCN3[C@@H]4C=C)O",
        "clear_atom_stereocenter",
        {"cip_code": "S", "occurrence": 0},
        tags=("multi-center", "natural-product"),
    ),
    StereoCase(
        "taxifolin-invert-center",
        "C1=CC(=C(C=C1[C@@H]2[C@H](C(=O)C3=C(C=C(C=C3O2)O)O)O)O)O",
        "invert_atom_stereocenter",
        {"cip_code": "R", "occurrence": 0},
        tags=("multi-center", "natural-product"),
    ),
    StereoCase(
        "reject-achiral-invert",
        "CCO",
        "invert_atom_stereocenter",
        {"atom_index": 0},
        expected_error="no assigned tetrahedral stereochemistry",
        tags=("reject", "achiral"),
    ),
    StereoCase(
        "reject-achiral-clear",
        "CCO",
        "clear_atom_stereocenter",
        {"atom_index": 0},
        expected_error="no assigned tetrahedral stereochemistry",
        tags=("reject", "achiral"),
    ),
    StereoCase(
        "reject-achiral-set",
        "c1ccccc1",
        "set_atom_stereocenter",
        {"atom_index": 0},
        configuration="R",
        expected_error="not a tetrahedral stereocenter",
        tags=("reject", "achiral"),
    ),
    StereoCase(
        "reject-invalid-index",
        "C[C@H](O)F",
        "clear_atom_stereocenter",
        {"atom_index": 99},
        expected_error="outside",
        tags=("reject", "invalid-index"),
    ),
    StereoCase(
        "reject-already-r",
        "C[C@H](O)F",
        "set_atom_stereocenter",
        {"cip_code": "R"},
        configuration="R",
        expected_error="already has the requested R",
        tags=("reject", "unchanged"),
    ),
)


def _select_atom(
    editor: MolHands,
    candidate_id: str,
    selector: dict[str, Any],
) -> int:
    if "atom_index" in selector:
        return int(selector["atom_index"])
    occurrence = int(selector.get("occurrence", 0))
    matches = []
    for atom in editor.inspect_candidate(candidate_id)["structure"]["atoms"]:
        if "element" in selector and atom["element"] != selector["element"]:
            continue
        if "cip_code" in selector and atom["cip_code"] != selector["cip_code"]:
            continue
        if "stereocenter" in selector and atom["stereocenter"] != selector["stereocenter"]:
            continue
        if (
            "potential_stereocenter" in selector
            and atom["potential_stereocenter"] != selector["potential_stereocenter"]
        ):
            continue
        matches.append(int(atom["atom_index"]))
    if occurrence >= len(matches):
        raise InvalidStructureError(
            f"stereochemistry selector matched {len(matches)} atoms, "
            f"but occurrence {occurrence} was requested"
        )
    return matches[occurrence]


def _arguments(
    editor: MolHands,
    parent: CandidateRecord,
    case: StereoCase,
) -> dict[str, Any]:
    arguments: dict[str, Any] = {
        "atom_index": _select_atom(editor, parent.candidate_id, case.selector)
    }
    if case.configuration is not None:
        arguments["configuration"] = case.configuration
    return arguments


def _instruction(
    case: StereoCase,
    parent_smiles: str,
    arguments: dict[str, Any],
) -> str:
    prefix = f"从 {parent_smiles} 开始，"
    index = arguments["atom_index"]
    if case.operation == "invert_atom_stereocenter":
        action = f"翻转原子索引 {index} 的四配位手性中心"
    elif case.operation == "set_atom_stereocenter":
        action = (
            f"将原子索引 {index} 设置为 "
            f"{arguments['configuration']} 构型"
        )
    elif case.operation == "clear_atom_stereocenter":
        action = f"清除原子索引 {index} 的四配位手性标记"
    else:
        raise ValueError(f"unsupported stereochemistry operation: {case.operation}")
    if case.expected_error:
        return prefix + action + "。如果操作不合法，返回明确错误，不要编造分子。"
    return prefix + action + "，保持其余结构不变。"


def generate_stereo_tasks() -> list[Task]:
    tasks: list[Task] = []
    for case in STEREO_CASES:
        with tempfile.TemporaryDirectory(
            prefix=f"molhands-stereo-{case.slug}-"
        ) as workdir:
            editor = MolHands(
                profile="general",
                state_dir=Path(workdir),
                enforce_profile=False,
            )
            parent = editor.register_reference(
                case.parent_smiles,
                label=f"stereo:parent:{case.slug}",
            )
            arguments = _arguments(editor, parent, case)
            instruction = _instruction(
                case,
                parent.canonical_smiles,
                arguments,
            )
            try:
                result = getattr(editor, case.operation)(
                    parent.candidate_id,
                    **arguments,
                )
            except MolHandsError as exc:
                if not case.expected_error:
                    raise RuntimeError(
                        f"{case.slug}: positive case failed: {exc}"
                    ) from exc
                if case.expected_error.casefold() not in str(exc).casefold():
                    raise RuntimeError(
                        f"{case.slug}: expected {case.expected_error!r}, got {exc}"
                    ) from exc
                tasks.append(
                    Task(
                        task_id=f"stereo-{case.slug}",
                        family="stereo_edit",
                        difficulty="medium",
                        split="test",
                        instruction=instruction,
                        parent_smiles=[parent.canonical_smiles],
                        operation=case.operation,
                        operation_arguments=arguments,
                        oracle=OracleSpec(
                            kind="reject",
                            expected_error_types=["InvalidStructureError"],
                            expected_error_contains=[case.expected_error],
                        ),
                        tags=["stereochemistry", *case.tags],
                        source="molhands-stereo-holdout-v1",
                    )
                )
                continue
            if case.expected_error:
                raise RuntimeError(f"{case.slug}: negative case unexpectedly succeeded")
            candidates = result if isinstance(result, list) else [result]
            if len(candidates) != 1:
                raise RuntimeError(f"{case.slug}: expected exactly one candidate")
            tasks.append(
                Task(
                    task_id=f"stereo-{case.slug}",
                    family="stereo_edit",
                    difficulty="hard" if "multi-center" in case.tags else "medium",
                    split="test",
                    instruction=instruction,
                    parent_smiles=[parent.canonical_smiles],
                    operation=case.operation,
                    operation_arguments=arguments,
                    oracle=OracleSpec(
                        kind="exact",
                        expected_smiles=[candidates[0].canonical_smiles],
                    ),
                    tags=["stereochemistry", *case.tags],
                    source="molhands-stereo-holdout-v1",
                )
            )
    audit_stereo_tasks(tasks)
    return tasks


def audit_stereo_tasks(tasks: list[Task]) -> dict[str, Any]:
    if not 12 <= len(tasks) <= 18:
        raise ValueError(f"stereo split has {len(tasks)} tasks, expected 12-18")
    if len({task.task_id for task in tasks}) != len(tasks):
        raise ValueError("stereo task IDs are not unique")
    if any(task.family != "stereo_edit" for task in tasks):
        raise ValueError("stereo split contains a task from another family")
    if any(not task.parent_smiles for task in tasks):
        raise ValueError("every stereo task must define a parent")
    if any(
        task.operation
        not in {
            "invert_atom_stereocenter",
            "set_atom_stereocenter",
            "clear_atom_stereocenter",
        }
        for task in tasks
    ):
        raise ValueError("stereo split contains an unsupported operation")
    return {
        "tasks": len(tasks),
        "structure_tasks": sum(task.oracle.kind == "exact" for task in tasks),
        "rejection_tasks": sum(task.oracle.kind == "reject" for task in tasks),
        "operations": sorted({task.operation for task in tasks}),
    }


DEFAULT_STEREO_TASK_PATH = (
    Path(__file__).with_name("data") / "test_stereo_tasks.jsonl"
)
DEFAULT_STEREO_LOCK_PATH = (
    Path(__file__).with_name("data") / "test_stereo_tasks.lock.json"
)


def stereo_task_sha256(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest().lower()


def write_stereo_tasks(
    path: str | Path = DEFAULT_STEREO_TASK_PATH,
    *,
    lock_path: str | Path = DEFAULT_STEREO_LOCK_PATH,
    force: bool = False,
) -> dict[str, Any]:
    destination = Path(path)
    lock_destination = Path(lock_path)
    if destination.exists() and not force:
        raise FileExistsError(f"stereo task file already exists: {destination}")
    tasks = generate_stereo_tasks()
    audit = audit_stereo_tasks(tasks)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        "".join(task.model_dump_json() + "\n" for task in tasks),
        encoding="utf-8",
    )
    lock = {
        "schema_version": "molhands-stereo-lock.v1",
        "created_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "task_file": destination.name,
        "sha256": stereo_task_sha256(destination),
        **audit,
    }
    lock_destination.write_text(
        json.dumps(lock, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return lock


def verify_stereo_tasks(
    path: str | Path = DEFAULT_STEREO_TASK_PATH,
    *,
    lock_path: str | Path = DEFAULT_STEREO_LOCK_PATH,
) -> dict[str, Any]:
    tasks = load_tasks(path)
    audit = audit_stereo_tasks(tasks)
    lock = json.loads(Path(lock_path).read_text(encoding="utf-8"))
    actual = stereo_task_sha256(path)
    if actual != lock["sha256"]:
        raise ValueError(
            f"stereo task hash changed: expected {lock['sha256']}, got {actual}"
        )
    if int(lock["tasks"]) != len(tasks):
        raise ValueError("stereo lock task count does not match the task file")
    return {**audit, "sha256": actual}
