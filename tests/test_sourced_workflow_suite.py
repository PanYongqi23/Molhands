from __future__ import annotations

import json
from pathlib import Path

from benchmarks.molhands_bench.runner import run_baseline
from benchmarks.molhands_bench.sourced_workflow_suite import (
    DEFAULT_LOCK_PATH,
    DEFAULT_TASK_PATH,
    generate_sourced_workflow_tasks,
    verify_sourced_workflow_tasks,
    write_sourced_workflow_tasks,
)
from benchmarks.molhands_bench.tasks import load_tasks


def test_sourced_workflow_suite_is_frozen_and_audited() -> None:
    audit = verify_sourced_workflow_tasks(
        DEFAULT_TASK_PATH,
        lock_path=DEFAULT_LOCK_PATH,
    )
    assert audit["task_count"] == 3
    assert audit["families"] == {
        "atom_edit": 1,
        "stereo_edit": 1,
        "substructure_replace": 1,
    }
    assert audit["workflows"] == {"chiral": 1, "materials": 1, "patent": 1}
    assert audit["locked"] is True


def test_sourced_workflow_tasks_execute_to_exact_targets() -> None:
    tasks = generate_sourced_workflow_tasks()
    direct = run_baseline(tasks, "molhands_direct")
    assert direct
    assert all(result.semantic_success for result in direct)
    for task in tasks:
        if "sourced-workflow:patent" in task.tags:
            assert "source:patent:US-20080187575-A1" in task.tags
        elif "sourced-workflow:materials" in task.tags:
            assert "source:doi:10.3390/ma14092349" in task.tags
        elif "sourced-workflow:chiral" in task.tags:
            assert "source:doi:10.1016/0039-128x(90)90002-s" in task.tags


def test_sourced_workflow_lock_can_be_regenerated_in_isolation(
    tmp_path: Path,
) -> None:
    path = tmp_path / "sourced_workflow.jsonl"
    lock = tmp_path / "sourced_workflow.lock.json"
    generated = write_sourced_workflow_tasks(path, lock_path=lock)
    assert generated["task_count"] == 3
    assert path.exists()
    assert lock.exists()
    assert len(load_tasks(path)) == 3


def test_figure4_records_public_downstream_retrieval() -> None:
    path = (
        Path(__file__).resolve().parents[1]
        / "reports"
        / "release_assets"
        / "paper_fig6_applications.json"
    )
    payload = json.loads(path.read_text(encoding="utf-8"))
    assert payload["schema_version"] == "molhands-paper-fig6-downstream.v1"
    assert payload["source"] == "OPV-DB v2.0.0 binary_strict_performance"
    assert payload["task_count"] == 40
    assert payload["source_license"] == "CC BY 4.0"
    arms = {arm["arm"]: arm for arm in payload["arms"]}
    assert arms["typed_tools"]["correct_record"] == 120
    assert arms["molhands"]["correct_record"] == 120
    assert arms["freeform"]["no_record"] == 48
    example = payload["example"]
    assert example["task"]["task_id"] == (
        "public-opvdb-o_to_s-2554229ecdb16752"
    )
    assert example["pce_max_percent"] == 10.4
    assert example["model"] == "Qwen3.8-Flash"
    assert example["freeform_status"] == "valid_but_wrong"
    assert example["molhands_status"] == "success"


def test_repaired_sourced_workflow_suite_reaches_pooled_result() -> None:
    path = (
        Path(__file__).resolve().parents[1]
        / "benchmarks"
        / "results"
        / "model_suites"
        / "sourced_workflows_20261217_final"
        / "suite.json"
    )
    payload = json.loads(path.read_text(encoding="utf-8"))
    assert payload["aggregates"]["DeepSeek-V4.1-Flash"]["molhands"]["success"] == 9
    assert payload["aggregates"]["Qwen3.8-Flash"]["molhands"]["success"] == 9
    assert payload["aggregates"]["GLM-4-FlashX"]["molhands"]["success"] == 0
    assert len(payload["cell_replacements"]) == 3
