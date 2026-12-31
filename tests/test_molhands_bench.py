from __future__ import annotations

import importlib.util
from collections import Counter

import pytest

from benchmarks.molhands_bench.models import OracleSpec, Submission, Task
from benchmarks.molhands_bench.oracles import evaluate_submission
from benchmarks.molhands_bench.runner import run_all_baselines
from benchmarks.molhands_bench.tasks import DEFAULT_TASK_PATH, load_tasks
from molhands.chemistry import validate_smiles

requires_molcano = pytest.mark.skipif(
    importlib.util.find_spec("molcano") is None,
    reason="MOLCANO is required for fused benchmark tasks",
)


def test_development_split_has_unique_tasks_and_supported_schema() -> None:
    tasks = load_tasks(DEFAULT_TASK_PATH)
    assert 50 <= len(tasks) <= 100
    assert len({task.task_id for task in tasks}) == len(tasks)
    assert all(task.instruction for task in tasks)
    counts = Counter(task.family for task in tasks)
    assert counts["atom_edit"] == 10
    assert counts["bond_edit"] == 10
    assert counts["substructure_replace"] == 10
    assert counts["fused_ring"] >= 8
    assert counts["fused_search"] >= 5
    assert counts["reject"] == 10
    for task in tasks:
        if task.oracle.kind == "reject":
            continue
        assert task.oracle.expected_smiles
        for smiles in task.oracle.expected_smiles:
            report = validate_smiles(smiles)
            assert report.valid is True
            assert report.canonical_smiles == smiles


def test_matching_structure_is_success_and_other_structure_is_semantic_failure() -> None:
    task = Task(
        task_id="oracle-smoke",
        family="atom_edit",
        difficulty="easy",
        instruction="Change benzene to pyridine.",
        parent_smiles=["c1ccccc1"],
        operation="mutate_atom",
        operation_arguments={"atom_index": 0, "new_element": "N"},
        oracle=OracleSpec(kind="exact", expected_smiles=["c1ccncc1"]),
    )
    success = evaluate_submission(
        task,
        Submission(outcome="structure", structures=["C1=CC=NC=C1"]),
        baseline="test",
    )
    assert success.semantic_success is True
    assert success.status == "success"

    mismatch = evaluate_submission(
        task,
        Submission(outcome="structure", structures=["c1ccccc1"]),
        baseline="test",
    )
    assert mismatch.semantic_success is False
    assert mismatch.status == "valid_but_wrong"


def test_reject_oracle_scores_semantic_rejection_without_internal_error_names() -> None:
    task = Task(
        task_id="reject-smoke",
        family="reject",
        difficulty="easy",
        instruction="Reject an unbonded pair.",
        parent_smiles=["c1ccccc1"],
        operation="change_bond",
        operation_arguments={
            "begin_atom_index": 0,
            "end_atom_index": 3,
            "order": "double",
        },
        oracle=OracleSpec(
            kind="reject",
            expected_error_types=["InvalidStructureError"],
            expected_error_contains=["not bonded"],
        ),
    )
    accepted = evaluate_submission(
        task,
        Submission(outcome="structure", structures=["c1ccccc1"]),
        baseline="test",
    )
    assert accepted.status == "wrong_rejection"

    rejected = evaluate_submission(
        task,
        Submission(
            outcome="rejected",
            error_type="missing_bond",
            message="the requested atom pair has no bond",
        ),
        baseline="test",
    )
    assert rejected.status == "success"

    unexplained = evaluate_submission(
        task,
        Submission(outcome="rejected"),
        baseline="test",
    )
    assert unexplained.status == "rejection_mismatch"


def test_all_development_oracles_accept_reference_outputs() -> None:
    tasks = load_tasks(DEFAULT_TASK_PATH)
    payload = run_all_baselines(tasks, baselines=["oracle"])
    assert payload["summaries"]["oracle"]["success"] == len(tasks)


@requires_molcano
def test_negative_and_direct_baselines_are_distinguishable() -> None:
    tasks = load_tasks(DEFAULT_TASK_PATH)
    payload = run_all_baselines(
        tasks,
        baselines=["parent", "invalid", "molhands_direct"],
    )
    assert payload["summaries"]["parent"]["success"] < len(tasks)
    assert payload["summaries"]["invalid"]["success"] == 0
    assert payload["summaries"]["molhands_direct"]["success"] == len(tasks)

