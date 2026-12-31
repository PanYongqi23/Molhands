from __future__ import annotations

import json
from pathlib import Path

from benchmarks.molhands_bench.public_downstream import (
    analyze_downstream_runs,
    build_public_downstream_suite,
    render_downstream_report,
    verify_public_downstream_suite,
)
from benchmarks.molhands_bench.runner import run_baseline
from benchmarks.molhands_bench.tasks import load_tasks

ROOT = Path(__file__).resolve().parents[1]


def _write_csv(path: Path) -> None:
    path.write_text(
        "id,doi_norm,acceptor_smiles,pce\n"
        "1,10.1000/example1,c1ccccc1F,10.0\n"
        "2,10.1000/example2,c1ccccc1Cl,12.0\n"
        "3,10.1000/example3,c1ccs1,8.0\n"
        "4,10.1000/example4,c1ccoc1,9.0\n",
        encoding="utf-8",
    )


def test_public_downstream_suite_is_frozen_and_directly_executable(
    tmp_path: Path,
) -> None:
    csv_path = tmp_path / "opvdb.csv"
    _write_csv(csv_path)
    task_path = tmp_path / "tasks.jsonl"
    lock_path = tmp_path / "tasks.lock.json"
    catalog_path = tmp_path / "catalog.json"

    audit = build_public_downstream_suite(
        csv_path,
        task_path=task_path,
        lock_path=lock_path,
        catalog_path=catalog_path,
        count=3,
    )
    assert audit["task_count"] == 3
    verified = verify_public_downstream_suite(
        task_path,
        lock_path=lock_path,
        catalog_path=catalog_path,
    )
    assert verified["task_set_sha256"] == audit["task_set_sha256"]

    tasks = load_tasks(task_path)
    direct = run_baseline(tasks, "molhands_direct")
    assert all(result.semantic_success for result in direct)


def test_public_downstream_analysis_distinguishes_wrong_and_missing_records(
    tmp_path: Path,
) -> None:
    csv_path = tmp_path / "opvdb.csv"
    _write_csv(csv_path)
    task_path = tmp_path / "tasks.jsonl"
    lock_path = tmp_path / "tasks.lock.json"
    catalog_path = tmp_path / "catalog.json"
    build_public_downstream_suite(
        csv_path,
        task_path=task_path,
        lock_path=lock_path,
        catalog_path=catalog_path,
        count=3,
    )
    tasks = load_tasks(task_path)
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    task = tasks[0]
    other_target = tasks[1].oracle.expected_smiles[0]

    payload = {
        "runs": [
            {
                "task_id": task.task_id,
                "model": "test-model",
                "arm": "molhands",
                "seed": 0,
                "submission": {
                    "outcome": "structure",
                    "structures": task.oracle.expected_smiles,
                },
                "evaluation": {"semantic_success": True},
            },
            {
                "task_id": task.task_id,
                "model": "test-model",
                "arm": "freeform",
                "seed": 0,
                "submission": {
                    "outcome": "structure",
                    "structures": [other_target],
                },
                "evaluation": {"semantic_success": False},
            },
        ]
    }
    analysis = analyze_downstream_runs(
        [payload],
        tasks=tasks,
        catalog=catalog,
        bootstrap_iterations=100,
    )
    assert analysis["aggregates"]["test-model"]["molhands"]["correct_record"] == 1
    assert analysis["aggregates"]["test-model"]["freeform"]["wrong_record"] == 1
    assert analysis["wrong_record_examples"]
    assert "wrong record" in render_downstream_report(analysis)


def test_main_downstream_figure_matches_frozen_analysis() -> None:
    figure = json.loads(
        (
            ROOT / "reports" / "release_assets"
            / "paper_fig6_applications.json"
        ).read_text(encoding="utf-8")
    )
    analysis = json.loads(
        (
            ROOT / "benchmarks" / "results" / "model_suites"
            / "public_downstream_20261218" / "downstream_analysis.json"
        ).read_text(encoding="utf-8")
    )
    assert figure["task_count"] == analysis["task_count"] == 40
    for arm in figure["arms"]:
        correct = sum(
            analysis["aggregates"][model][arm["arm"]]["correct_record"]
            for model in analysis["models"]
        )
        no_record = sum(
            analysis["aggregates"][model][arm["arm"]]["no_record"]
            for model in analysis["models"]
        )
        assert arm["correct_record"] == correct
        assert arm["no_record"] == no_record
