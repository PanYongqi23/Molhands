from __future__ import annotations

import json
from pathlib import Path

from benchmarks.molhands_bench.application_suite import (
    DEFAULT_APPLICATION_LOCK_PATH,
    DEFAULT_APPLICATION_TASK_PATH,
    audit_application_tasks,
    generate_application_tasks,
    verify_application_tasks,
    write_application_report,
)
from benchmarks.molhands_bench.runner import run_baseline
from benchmarks.molhands_bench.tasks import load_tasks


def test_application_suite_is_frozen_and_balanced() -> None:
    audit = verify_application_tasks(
        DEFAULT_APPLICATION_TASK_PATH,
        lock_path=DEFAULT_APPLICATION_LOCK_PATH,
    )
    assert audit["task_count"] == 12
    assert audit["scenarios"] == {
        "p0_materials": 4,
        "p1_literature_audit": 4,
        "p2_chiral_analog": 4,
    }
    assert audit["locked"] is True


def test_application_suite_derives_audited_tasks_without_relaxing_oracles() -> None:
    tasks = generate_application_tasks()
    audit_application_tasks(tasks)
    assert len({task.oracle.kind for task in tasks}) == 3
    assert all(
        any(tag.startswith("application:") for tag in task.tags)
        for task in tasks
    )

    direct = run_baseline(tasks, "molhands_direct")
    assert all(result.semantic_success for result in direct)


def test_application_suite_lock_can_be_regenerated_in_an_isolated_directory(
    tmp_path: Path,
) -> None:
    from benchmarks.molhands_bench.application_suite import write_application_tasks

    path = tmp_path / "application.jsonl"
    lock = tmp_path / "application.lock.json"
    generated = write_application_tasks(path, lock_path=lock)
    assert generated["task_count"] == 12
    assert path.exists()
    assert lock.exists()
    assert len(load_tasks(path)) == 12


def test_application_report_groups_runs_by_scenario(tmp_path: Path) -> None:
    task = next(
        item
        for item in load_tasks(DEFAULT_APPLICATION_TASK_PATH)
        if "application:p0_materials" in item.tags
    )
    run_path = tmp_path / "results.json"
    run_path.write_text(
        json.dumps(
            {
                "manifest": {"model": "scripted-model"},
                "summaries": {
                    "molhands": {
                        "success": 1,
                        "total": 1,
                        "success_rate": 1.0,
                        "valid_but_wrong": 0,
                        "invalid": 0,
                        "wrong_rejection": 0,
                        "rejection_mismatch": 0,
                        "failed": 0,
                        "call_count": 1,
                        "total_tokens": 2,
                        "estimated_cost": None,
                    }
                },
                "runs": [
                    {
                        "task_id": task.task_id,
                        "arm": "molhands",
                        "evaluation": {
                            "status": "success",
                            "semantic_success": True,
                        },
                        "metadata": {
                            "call_count": 1,
                            "total_tokens": 2,
                            "estimated_cost": None,
                        },
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    output = tmp_path / "report"
    report = write_application_report([run_path], output=output)
    p0 = next(
        row
        for row in report["rows"]
        if row["scenario"] == "p0_materials"
    )
    assert p0["success"] == 1
    assert p0["total"] == 1
    assert (output / "REPORT.md").exists()
