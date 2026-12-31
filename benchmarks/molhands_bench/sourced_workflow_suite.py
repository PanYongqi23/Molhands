"""Frozen workflow cases taken from published patents and research articles.

The three cases cover a patent analog pair, a paper-reported structure
comparison, and a reported enantiomer pair. Each case records the publication
or patent as its source and exercises an operation already supported by
MolHands.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from molhands import MolHands
from molhands.chemistry import validate_smiles

from .models import OracleSpec, Task, TaskStep
from .tasks import load_tasks

DATA_DIR = Path(__file__).with_name("data")
DEFAULT_TASK_PATH = DATA_DIR / "test_sourced_workflow_tasks.jsonl"
DEFAULT_LOCK_PATH = DATA_DIR / "test_sourced_workflow_tasks.lock.json"

CASES: tuple[dict[str, Any], ...] = (
    {
        "task_id": "sourced-patent-piperidine-to-piperazine",
        "family": "atom_edit",
        "difficulty": "hard",
        "instruction": (
            "Drug analog optimization: in Compound 191 of US 2008/0187575 A1, "
            "convert the piperidine ring into a piperazine ring by replacing "
            "the 4-position carbon bearing the ethoxycarbonyl group with "
            "nitrogen, obtaining Compound 192. Preserve the carbamate, amide, "
            "pyrimidine, pyridine, and aryl portions."
        ),
        "parent_smiles": (
            "CCOC(=O)C1CCN(CC(=O)Nc2ccc(C)c"
            "(Nc3nccc(-c4cccnc4)n3)c2)CC1"
        ),
        "operation": "mutate_atom",
        "operation_arguments": {"atom_index": 5, "new_element": "N"},
        "expected_smiles": (
            "CCOC(=O)N1CCN(CC(=O)Nc2ccc(C)c"
            "(Nc3nccc(-c4cccnc4)n3)c2)CC1"
        ),
        "tags": [
            "sourced-workflow:patent",
            "source:patent:US-20080187575-A1",
            "source:location:Compound-List-191-to-192",
            "source:compound:191",
            "source:compound:192",
        ],
        "source": (
            "sourced-workflow-v1:US-20080187575-A1:"
            "compound-191-to-compound-192"
        ),
    },
    {
        "task_id": "sourced-materials-bczb-ppi-to-moczb-ppi",
        "family": "substructure_replace",
        "difficulty": "hard",
        "instruction": (
            "OLED analog comparison: convert both 3,6-di-tert-butyl "
            "substituents of BCzB-PPI to 3,6-dimethoxy groups, producing "
            "MoCzB-PPI (Yu and Xiao, 2021). Preserve the "
            "phenanthroimidazole acceptor and biphenyl bridge."
        ),
        "parent_smiles": (
            "CC(C)(C)c1ccc2c(c1)c1cc(C(C)(C)C)ccc1n2-"
            "c1ccc(-c2ccc(-c3nc4c5ccccc5c5ccccc5c4n3-c3ccccc3)"
            "cc2)cc1"
        ),
        "operation": "replace_substructure",
        "operation_arguments": {
            "old_smarts": "[C]([CH3])([CH3])[CH3]",
            "new_fragment_smiles": "OC",
            "replace_all": True,
            "limit": 100,
        },
        "expected_smiles": (
            "COc1ccc2c(c1)c1cc(OC)ccc1n2-"
            "c1ccc(-c2ccc(-c3nc4c5ccccc5c5ccccc5c4n3-c3ccccc3)cc2)cc1"
        ),
        "tags": [
            "sourced-workflow:materials",
            "source:doi:10.3390/ma14092349",
            "source:location:Scheme-1",
            "source:compound:BCzB-PPI-to-MoCzB-PPI",
        ],
        "source": (
            "sourced-workflow-v1:DOI-10.3390-ma14092349:"
            "BCzB-PPI-to-MoCzB-PPI"
        ),
    },
    {
        "task_id": "sourced-chiral-cortisol-to-11-epicortisol",
        "family": "stereo_edit",
        "difficulty": "hard",
        "instruction": (
            "Steroid analog optimization: invert only the C11 stereocenter "
            "of cortisol to obtain 11-epicortisol. Preserve the other "
            "stereocenters, the ketone and hydroxyl groups, and the full "
            "steroid skeleton."
        ),
        "parent_smiles": (
            "C[C@]12CCC(=O)C=C1CC[C@@H]1[C@@H]2"
            "[C@@H](O)C[C@@]2(C)[C@H]1CC[C@]2(O)C(=O)CO"
        ),
        "operation": "invert_atom_stereocenter",
        "operation_arguments": {"atom_index": 12},
        "expected_smiles": (
            "C[C@]12CCC(=O)C=C1CC[C@@H]1[C@@H]2"
            "[C@H](O)C[C@@]2(C)[C@H]1CC[C@]2(O)C(=O)CO"
        ),
        "tags": [
            "sourced-workflow:chiral",
            "source:doi:10.1016/0039-128x(90)90002-s",
            "source:pmid:2159195",
            "pubchem-cid:5754",
            "pubchem-cid:229860",
        ],
        "source": (
            "sourced-workflow-v1:PMID-2159195:"
            "cortisol-to-11-epicortisol"
        ),
    },
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def task_set_sha256(tasks: list[Task]) -> str:
    payload = "\n".join(
        json.dumps(task.model_dump(mode="json"), sort_keys=True)
        for task in tasks
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def generate_sourced_workflow_tasks() -> list[Task]:
    tasks: list[Task] = []
    for case in CASES:
        parent = str(case["parent_smiles"])
        target = str(case["expected_smiles"])
        parent_report = validate_smiles(parent)
        target_report = validate_smiles(target)
        if not parent_report.valid or parent_report.canonical_smiles != parent:
            raise ValueError(f"{case['task_id']} has a non-canonical parent")
        if not target_report.valid or target_report.canonical_smiles != target:
            raise ValueError(f"{case['task_id']} has a non-canonical target")
        def step_targets(step: dict[str, Any]) -> list[str]:
            value = step["expected_smiles"]
            return [value] if isinstance(value, str) else list(value)

        steps = [
            TaskStep(
                instruction=str(step["instruction"]),
                operation=str(step["operation"]),
                operation_arguments=dict(step["operation_arguments"]),
                expected_smiles=step_targets(step),
            )
            for step in case.get("steps", [])
        ]
        tasks.append(
            Task(
                task_id=str(case["task_id"]),
                family=str(case["family"]),
                difficulty=str(case["difficulty"]),
                split="test",
                instruction=str(case["instruction"]),
                parent_smiles=[parent],
                operation=str(case["operation"]),
                operation_arguments=dict(case["operation_arguments"]),
                steps=steps,
                oracle=OracleSpec(kind="exact", expected_smiles=[target]),
                tags=list(case["tags"]),
                source=str(case["source"]),
            )
        )
    audit_sourced_workflow_tasks(tasks)
    return tasks


def _execute(task: Task) -> str:
    with tempfile.TemporaryDirectory(
        prefix=f"molhands-sourced-{task.task_id}-"
    ) as workdir:
        editor = MolHands(
            profile="general",
            state_dir=Path(workdir),
            enforce_profile=False,
        )
        parent = editor.register_reference(
            task.parent_smiles[0],
            label=f"sourced-workflow:parent:{task.task_id}",
        )
        current = parent
        operations = (
            [
                (step.operation, step.operation_arguments)
                for step in task.steps
            ]
            if task.steps
            else [(task.operation, task.operation_arguments)]
        )
        for operation, step_arguments in operations:
            arguments = dict(step_arguments)
            arguments["candidate_id"] = current.candidate_id
            result = getattr(editor, operation)(**arguments)
            current = result[0] if isinstance(result, list) else result
        return current.canonical_smiles


def audit_sourced_workflow_tasks(tasks: list[Task]) -> dict[str, Any]:
    if len(tasks) != 3:
        raise ValueError(
            f"sourced workflow suite has {len(tasks)} tasks, expected 3"
        )
    if len({task.task_id for task in tasks}) != len(tasks):
        raise ValueError("sourced workflow task IDs are not unique")
    if {task.split for task in tasks} != {"test"}:
        raise ValueError("sourced workflow tasks must use split=test")

    for task in tasks:
        if len(task.parent_smiles) != 1:
            raise ValueError(f"{task.task_id} must have one parent")
        if task.oracle.kind != "exact" or len(task.oracle.expected_smiles) != 1:
            raise ValueError(f"{task.task_id} must have one exact target")
        actual = _execute(task)
        expected = task.oracle.expected_smiles[0]
        if actual != expected:
            raise ValueError(
                f"{task.task_id} operation produced {actual}, expected {expected}"
            )
        if not any(tag.startswith("sourced-workflow:") for tag in task.tags):
            raise ValueError(f"{task.task_id} has no workflow tag")
        if not any(tag.startswith("source:") for tag in task.tags):
            raise ValueError(f"{task.task_id} has no source provenance")

    return {
        "task_count": len(tasks),
        "families": {
            family: sum(task.family == family for task in tasks)
            for family in sorted({task.family for task in tasks})
        },
        "workflows": {
            tag.split(":", 1)[1]: sum(
                f"sourced-workflow:{tag.split(':', 1)[1]}" in task.tags
                for task in tasks
            )
            for tag in sorted(
                {
                    tag
                    for task in tasks
                    for tag in task.tags
                    if tag.startswith("sourced-workflow:")
                }
            )
        },
        "oracles": {"exact": len(tasks)},
        "task_set_sha256": task_set_sha256(tasks),
    }


def write_sourced_workflow_tasks(
    path: str | Path = DEFAULT_TASK_PATH,
    *,
    lock_path: str | Path = DEFAULT_LOCK_PATH,
    force: bool = False,
) -> dict[str, Any]:
    destination = Path(path)
    lock_destination = Path(lock_path)
    if lock_destination.exists() and not force:
        raise FileExistsError(
            f"refusing to replace frozen sourced-workflow lock: {lock_destination}"
        )
    tasks = generate_sourced_workflow_tasks()
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        "".join(task.model_dump_json() + "\n" for task in tasks),
        encoding="utf-8",
    )
    audit = audit_sourced_workflow_tasks(tasks)
    lock = {
        "schema_version": "molhands-sourced-workflow-lock.v1",
        "created_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "task_file": destination.name,
        "file_sha256": _sha256(destination),
        **audit,
    }
    lock_destination.write_text(
        json.dumps(lock, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return lock


def verify_sourced_workflow_tasks(
    path: str | Path = DEFAULT_TASK_PATH,
    *,
    lock_path: str | Path = DEFAULT_LOCK_PATH,
) -> dict[str, Any]:
    tasks = load_tasks(path)
    audit = audit_sourced_workflow_tasks(tasks)
    lock = json.loads(Path(lock_path).read_text(encoding="utf-8"))
    actual = _sha256(Path(path))
    if actual != lock.get("file_sha256"):
        raise ValueError(
            f"sourced workflow task hash changed: expected "
            f"{lock.get('file_sha256')}, got {actual}"
        )
    if audit["task_set_sha256"] != lock.get("task_set_sha256"):
        raise ValueError(
            "sourced workflow canonical task-set hash changed"
        )
    return {**audit, "file_sha256": actual, "locked": True}


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    generate = subparsers.add_parser("generate")
    generate.add_argument("--output", type=Path, default=DEFAULT_TASK_PATH)
    generate.add_argument("--lock", type=Path, default=DEFAULT_LOCK_PATH)
    generate.add_argument("--force", action="store_true")
    audit = subparsers.add_parser("audit")
    audit.add_argument("--tasks", type=Path, default=DEFAULT_TASK_PATH)
    audit.add_argument("--lock", type=Path, default=DEFAULT_LOCK_PATH)
    return parser


def main() -> int:
    args = _parser().parse_args()
    if args.command == "generate":
        payload = write_sourced_workflow_tasks(
            args.output,
            lock_path=args.lock,
            force=args.force,
        )
    elif args.command == "audit":
        payload = verify_sourced_workflow_tasks(
            args.tasks,
            lock_path=args.lock,
        )
    else:
        raise AssertionError("unreachable")
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
