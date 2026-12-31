"""Build the capability-matched strong-control task suite.

The suite combines three already frozen sets:

* 48 size-balanced local edits;
* 18 fused-ring generalization tasks; and
* 24 mixed-operation trajectory tasks.

Both compared interfaces receive the same chemical backend, operation
catalog, prompts, context, and correction budget.  The control hides
persistent candidate identities and provenance, so the comparison isolates
the stateful action-layer contribution rather than operation coverage.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from .model_experiment import task_set_sha256
from .tasks import load_tasks

DATA_DIR = Path(__file__).with_name("data")
DEFAULT_SIZE_TASK_PATH = DATA_DIR / "test_size_balanced_v2_tasks.jsonl"
DEFAULT_FUSION_TASK_PATH = DATA_DIR / "test_fusion_generalization_tasks.jsonl"
DEFAULT_TRAJECTORY_TASK_PATH = DATA_DIR / "test_mixed_trajectory_tasks.jsonl"
DEFAULT_MATCHED_TASK_PATH = DATA_DIR / "test_capability_matched_tasks.jsonl"
DEFAULT_MATCHED_LOCK_PATH = DATA_DIR / "test_capability_matched_tasks.lock.json"


def build_capability_matched_suite(
    output: Path = DEFAULT_MATCHED_TASK_PATH,
    *,
    lock_path: Path | None = DEFAULT_MATCHED_LOCK_PATH,
) -> dict[str, Any]:
    source_paths = [
        DEFAULT_SIZE_TASK_PATH,
        DEFAULT_FUSION_TASK_PATH,
        DEFAULT_TRAJECTORY_TASK_PATH,
    ]
    tasks = []
    for source_path in source_paths:
        tasks.extend(load_tasks(source_path))

    task_ids = [task.task_id for task in tasks]
    duplicates = sorted(
        task_id
        for task_id, count in Counter(task_ids).items()
        if count > 1
    )
    if duplicates:
        raise ValueError(
            "capability-matched suite contains duplicate task IDs: "
            + ", ".join(duplicates)
        )

    output.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        json.dumps(task.model_dump(mode="json"), ensure_ascii=False, sort_keys=True)
        for task in tasks
    ]
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    fingerprint = task_set_sha256(tasks)
    audit = {
        "schema_version": "molhands-capability-matched-suite.v1",
        "created_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "description": (
            "Frozen 90-task capability-matched comparison suite combining "
            "balanced local edits, fusion generalization, and mixed trajectories."
        ),
        "task_count": len(tasks),
        "task_families": dict(
            sorted(Counter(task.family for task in tasks).items())
        ),
        "source_files": [
            {
                "path": str(path),
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            }
            for path in source_paths
        ],
        "task_set_sha256": fingerprint,
        "compared_arms": ["typed_tools", "molhands"],
        "control_contract": {
            "same_backend": True,
            "same_operation_coverage": True,
            "same_model_context": True,
            "same_correction_budget": True,
            "same_internal_candidate_record": True,
            "compared_factor": (
                "model-facing candidate labels: short scoped labels versus "
                "persistent identifiers"
            ),
        },
    }
    if lock_path is not None:
        lock_path.write_text(
            json.dumps(audit, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
    return audit


def verify_capability_matched_suite(
    tasks_path: Path = DEFAULT_MATCHED_TASK_PATH,
    *,
    lock_path: Path = DEFAULT_MATCHED_LOCK_PATH,
) -> dict[str, Any]:
    tasks = load_tasks(tasks_path)
    expected = json.loads(lock_path.read_text(encoding="utf-8"))
    actual_hash = task_set_sha256(tasks)
    if actual_hash != expected["task_set_sha256"]:
        raise ValueError(
            "capability-matched suite hash mismatch: "
            f"{actual_hash} != {expected['task_set_sha256']}"
        )
    if len(tasks) != int(expected["task_count"]):
        raise ValueError("capability-matched suite task count mismatch")
    return {
        "task_count": len(tasks),
        "task_set_sha256": actual_hash,
        "task_families": dict(
            sorted(Counter(task.family for task in tasks).items())
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    build = subparsers.add_parser("build")
    build.add_argument("--output", type=Path, default=DEFAULT_MATCHED_TASK_PATH)
    build.add_argument("--lock", type=Path, default=DEFAULT_MATCHED_LOCK_PATH)

    verify = subparsers.add_parser("verify")
    verify.add_argument("--tasks", type=Path, default=DEFAULT_MATCHED_TASK_PATH)
    verify.add_argument("--lock", type=Path, default=DEFAULT_MATCHED_LOCK_PATH)

    args = parser.parse_args()
    if args.command == "build":
        payload = build_capability_matched_suite(
            args.output,
            lock_path=args.lock,
        )
    else:
        payload = verify_capability_matched_suite(
            args.tasks,
            lock_path=args.lock,
        )
    print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
