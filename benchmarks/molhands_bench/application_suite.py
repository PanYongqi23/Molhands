"""Frozen benchmark suite for the public MolHands application showcases.

The suite turns existing, independently audited edit tasks into three
application contexts:

* P0: materials fused-ring candidate construction;
* P1: paper/patent structure-claim verification;
* P2: chiral analog safety editing.

Only the instruction wrapper and tags change. Parent structures, operations,
oracles, file hashes, and model adapters remain the same as the source splits.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from molhands.chemistry import validate_smiles

from .models import Task
from .tasks import load_tasks

DATA_DIR = Path(__file__).with_name("data")
DEFAULT_APPLICATION_TASK_PATH = DATA_DIR / "test_application_tasks.jsonl"
DEFAULT_APPLICATION_LOCK_PATH = DATA_DIR / "test_application_tasks.lock.json"

SOURCE_TASKS = {
    "ring_fusion": DATA_DIR / "test_ring_fusion_tasks.jsonl",
    "local_edit": DATA_DIR / "test_tasks.jsonl",
    "stereochemistry": DATA_DIR / "test_stereo_tasks.jsonl",
}

SCENARIO_SPECS = {
    "p0_materials": {
        "label": "材料稠环候选扩展",
        "source": "ring_fusion",
        "instruction_prefix": "材料候选扩展：",
        "task_ids": [
            "ring-fusion-carbazole-benzene-c-c",
            "ring-fusion-dibenzothiophene-thiophene-c-c",
            "ring-fusion-anthracene-pyrrole-c-c",
            "ring-fusion-triazine124-imidazole-c-n",
        ],
    },
    "p1_literature_audit": {
        "label": "论文/专利结构核对",
        "source": "local_edit",
        "instruction_prefix": "论文或专利结构核对：",
        "task_ids": [
            "holdout-tadf-primary-atom-1",
            "holdout-electrolyte-primary-replace",
            "holdout-sugar-primary-replace",
            "holdout-electrolyte-secondary-reject",
        ],
    },
    "p2_chiral_analog": {
        "label": "手性类似物安全编辑",
        "source": "stereochemistry",
        "instruction_prefix": "手性类似物审计：",
        "task_ids": [
            "stereo-assign-unassigned-s",
            "stereo-glucose-invert-first-r",
            "stereo-quinine-clear-center",
            "stereo-reject-already-r",
        ],
    },
}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def task_set_sha256(tasks: list[Task]) -> str:
    payload = "\n".join(
        json.dumps(task.model_dump(mode="json"), sort_keys=True)
        for task in tasks
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def generate_application_tasks() -> list[Task]:
    source_tasks: dict[str, Task] = {}
    for path in SOURCE_TASKS.values():
        source_tasks.update({task.task_id: task for task in load_tasks(path)})

    tasks: list[Task] = []
    for scenario, spec in SCENARIO_SPECS.items():
        for source_task_id in spec["task_ids"]:
            try:
                source = source_tasks[source_task_id]
            except KeyError as exc:
                raise ValueError(
                    f"application task source is missing: {source_task_id}"
                ) from exc
            instruction = str(spec["instruction_prefix"]) + source.instruction
            tasks.append(
                source.model_copy(
                    update={
                        "task_id": f"application-{scenario}-{source.task_id}",
                        "split": "test",
                        "instruction": instruction,
                        "tags": [
                            *source.tags,
                            f"application:{scenario}",
                            f"application-source:{source.task_id}",
                        ],
                        "source": f"molhands-application-suite-v1:{source.source}",
                    },
                    deep=True,
                )
            )
    audit_application_tasks(tasks)
    return tasks


def audit_application_tasks(tasks: list[Task]) -> dict[str, Any]:
    if len(tasks) != 12:
        raise ValueError(f"application suite has {len(tasks)} tasks, expected 12")
    if len({task.task_id for task in tasks}) != len(tasks):
        raise ValueError("application task IDs are not unique")
    if {task.split for task in tasks} != {"test"}:
        raise ValueError("application tasks must use split=test")

    scenario_counts: Counter[str] = Counter()
    for task in tasks:
        scenario_tags = [
            tag.split(":", 1)[1]
            for tag in task.tags
            if tag.startswith("application:")
        ]
        if len(scenario_tags) != 1:
            raise ValueError(
                f"{task.task_id} must have exactly one application tag"
            )
        scenario = scenario_tags[0]
        scenario_counts[scenario] += 1
        if scenario not in SCENARIO_SPECS:
            raise ValueError(f"{task.task_id} has unknown application: {scenario}")
        if not task.instruction.startswith(
            str(SCENARIO_SPECS[scenario]["instruction_prefix"])
        ):
            raise ValueError(f"{task.task_id} has an unexpected instruction prefix")
        if not task.parent_smiles:
            raise ValueError(f"{task.task_id} has no parent structure")
        for smiles in task.parent_smiles:
            report = validate_smiles(smiles)
            if not report.valid or report.canonical_smiles != smiles:
                raise ValueError(f"{task.task_id} contains a non-canonical parent")
        if task.oracle.kind == "reject":
            if not task.oracle.expected_error_types:
                raise ValueError(f"{task.task_id} has no rejection oracle")
        else:
            if not task.oracle.expected_smiles:
                raise ValueError(f"{task.task_id} has no structure oracle")
            for smiles in task.oracle.expected_smiles:
                report = validate_smiles(smiles)
                if not report.valid:
                    raise ValueError(f"{task.task_id} contains an invalid target")

    expected = {scenario: 4 for scenario in SCENARIO_SPECS}
    if dict(scenario_counts) != expected:
        raise ValueError(
            f"application scenario balance is {dict(scenario_counts)}, "
            f"expected {expected}"
        )
    return {
        "task_count": len(tasks),
        "scenarios": dict(sorted(scenario_counts.items())),
        "families": dict(sorted(Counter(task.family for task in tasks).items())),
        "oracles": dict(
            sorted(Counter(task.oracle.kind for task in tasks).items())
        ),
        "task_set_sha256": task_set_sha256(tasks),
    }


def write_application_tasks(
    path: str | Path = DEFAULT_APPLICATION_TASK_PATH,
    *,
    lock_path: str | Path = DEFAULT_APPLICATION_LOCK_PATH,
    force: bool = False,
) -> dict[str, Any]:
    destination = Path(path)
    lock_destination = Path(lock_path)
    if lock_destination.exists() and not force:
        raise FileExistsError(
            f"refusing to replace frozen application lock: {lock_destination}"
        )
    tasks = generate_application_tasks()
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        "".join(task.model_dump_json() + "\n" for task in tasks),
        encoding="utf-8",
    )
    audit = audit_application_tasks(tasks)
    lock = {
        "schema_version": "molhands-application-lock.v1",
        "created_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "task_file": destination.name,
        "file_sha256": _sha256(destination),
        "source_tasks": {
            key: {"file": path.name, "sha256": _sha256(path)}
            for key, path in SOURCE_TASKS.items()
        },
        **audit,
    }
    lock_destination.write_text(
        json.dumps(lock, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return lock


def verify_application_tasks(
    path: str | Path = DEFAULT_APPLICATION_TASK_PATH,
    *,
    lock_path: str | Path = DEFAULT_APPLICATION_LOCK_PATH,
) -> dict[str, Any]:
    tasks = load_tasks(path)
    audit = audit_application_tasks(tasks)
    lock = json.loads(Path(lock_path).read_text(encoding="utf-8"))
    actual = _sha256(Path(path))
    if actual != lock.get("file_sha256"):
        raise ValueError(
            "application task hash changed: "
            f"expected {lock.get('file_sha256')}, got {actual}"
        )
    if audit["task_set_sha256"] != lock.get("task_set_sha256"):
        raise ValueError("application canonical task-set hash changed")
    return {**audit, "file_sha256": actual, "locked": True}


def _summary_row(summary: dict[str, Any]) -> dict[str, Any]:
    return {
        "success": int(summary["success"]),
        "total": int(summary["total"]),
        "success_rate": float(summary["success_rate"]),
        "valid_but_wrong": int(summary.get("valid_but_wrong", 0)),
        "invalid": int(summary.get("invalid", 0)),
        "wrong_rejection": int(summary.get("wrong_rejection", 0)),
        "rejection_mismatch": int(summary.get("rejection_mismatch", 0)),
        "failed": int(summary.get("failed", 0)),
        "calls": int(summary.get("call_count", 0)),
        "tokens": int(summary.get("total_tokens", 0)),
        "cost": summary.get("estimated_cost"),
    }


def write_application_report(
    run_paths: list[Path],
    *,
    tasks_path: Path = DEFAULT_APPLICATION_TASK_PATH,
    output: Path,
) -> dict[str, Any]:
    tasks = load_tasks(tasks_path)
    task_by_id = {task.task_id: task for task in tasks}
    scenarios = {scenario: spec["label"] for scenario, spec in SCENARIO_SPECS.items()}
    rows: list[dict[str, Any]] = []
    payloads = []
    for run_path in run_paths:
        payload = json.loads(run_path.read_text(encoding="utf-8"))
        payloads.append(payload)
        model = str(payload["manifest"]["model"])
        for arm, summary in payload["summaries"].items():
            rows.append(
                {
                    "model": model,
                    "scenario": "all",
                    "arm": arm,
                    **_summary_row(summary),
                }
            )
            for scenario in scenarios:
                selected = [
                    run
                    for run in payload["runs"]
                    if run["arm"] == arm
                    and (
                        f"application:{scenario}"
                        in task_by_id[str(run["task_id"])].tags
                    )
                ]
                status = Counter(
                    run["evaluation"]["status"] for run in selected
                )
                success = sum(
                    bool(run["evaluation"]["semantic_success"])
                    for run in selected
                )
                calls = sum(
                    int(run["metadata"].get("call_count", 0))
                    for run in selected
                )
                tokens = sum(
                    int(run["metadata"].get("total_tokens", 0))
                    for run in selected
                )
                known_cost = [
                    float(value)
                    for run in selected
                    if (value := run["metadata"].get("estimated_cost")) is not None
                ]
                rows.append(
                    {
                        "model": model,
                        "scenario": scenario,
                        "arm": arm,
                        "success": success,
                        "total": len(selected),
                        "success_rate": success / len(selected) if selected else 0.0,
                        "valid_but_wrong": status.get("valid_but_wrong", 0),
                        "invalid": status.get("invalid", 0),
                        "wrong_rejection": status.get("wrong_rejection", 0),
                        "rejection_mismatch": status.get("rejection_mismatch", 0),
                        "failed": status.get("failed", 0),
                        "calls": calls,
                        "tokens": tokens,
                        "cost": (
                            sum(known_cost) if len(known_cost) == len(selected) else None
                        ),
                    }
                )

    output.mkdir(parents=True, exist_ok=True)
    report_payload = {
        "schema_version": "molhands-application-report.v1",
        "created_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "task_file": str(tasks_path),
        "task_set_sha256": task_set_sha256(tasks),
        "scenario_labels": scenarios,
        "rows": rows,
        "source_runs": [str(path) for path in run_paths],
    }
    (output / "application_results.json").write_text(
        json.dumps(report_payload, ensure_ascii=False, indent=2, sort_keys=True)
        + "\n",
        encoding="utf-8",
    )
    with (output / "application_results.csv").open("w", encoding="utf-8") as handle:
        columns = [
            "model",
            "scenario",
            "arm",
            "success",
            "total",
            "success_rate",
            "valid_but_wrong",
            "invalid",
            "wrong_rejection",
            "rejection_mismatch",
            "failed",
            "calls",
            "tokens",
            "cost",
        ]
        handle.write(",".join(columns) + "\n")
        for row in rows:
            handle.write(
                ",".join(
                    "" if row[column] is None else str(row[column])
                    for column in columns
                )
                + "\n"
            )

    lines = [
        "# MolHands application scenario benchmark",
        "",
        f"Tasks: {len(tasks)} (4 per scenario).",
        f"Task-set SHA-256: `{task_set_sha256(tasks)}`",
        "",
        "The source tasks, operations, and oracles are identical to the audited",
        "underlying benchmark. Only the application context and tags are new.",
        "",
    ]
    for scenario, label in scenarios.items():
        lines.extend(
            [
                f"## {scenario}: {label}",
                "",
                (
                    "| model | arm | success | valid but wrong | invalid | "
                    "rejection errors | calls | tokens |"
                ),
                "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
            ]
        )
        for row in rows:
            if row["scenario"] != scenario:
                continue
            rejection_errors = row["wrong_rejection"] + row["rejection_mismatch"]
            lines.append(
                f"| `{row['model']}` | {row['arm']} | "
                f"{row['success']}/{row['total']} ({row['success_rate']:.1%}) | "
                f"{row['valid_but_wrong']} | {row['invalid']} | "
                f"{rejection_errors} | {row['calls']} | {row['tokens']} |"
            )
        lines.append("")
    (output / "REPORT.md").write_text("\n".join(lines), encoding="utf-8")
    return report_payload


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    generate = subparsers.add_parser("generate")
    generate.add_argument("--output", type=Path, default=DEFAULT_APPLICATION_TASK_PATH)
    generate.add_argument("--lock", type=Path, default=DEFAULT_APPLICATION_LOCK_PATH)
    generate.add_argument("--force", action="store_true")
    audit = subparsers.add_parser("audit")
    audit.add_argument("--tasks", type=Path, default=DEFAULT_APPLICATION_TASK_PATH)
    audit.add_argument("--lock", type=Path, default=DEFAULT_APPLICATION_LOCK_PATH)
    report = subparsers.add_parser("report")
    report.add_argument("--run", type=Path, action="append", required=True)
    report.add_argument("--tasks", type=Path, default=DEFAULT_APPLICATION_TASK_PATH)
    report.add_argument("--output", type=Path, required=True)
    return parser


def main() -> None:
    args = _parser().parse_args()
    if args.command == "generate":
        payload = write_application_tasks(
            args.output,
            lock_path=args.lock,
            force=args.force,
        )
    elif args.command == "audit":
        payload = verify_application_tasks(args.tasks, lock_path=args.lock)
    elif args.command == "report":
        payload = write_application_report(
            args.run,
            tasks_path=args.tasks,
            output=args.output,
        )
    else:
        raise AssertionError("unreachable")
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
