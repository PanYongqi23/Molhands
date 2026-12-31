"""Tests for paraphrase and atom-index robustness variants."""

from __future__ import annotations

import tempfile
from pathlib import Path

from benchmarks.molhands_bench.adapters import _execute_action, build_task_context
from benchmarks.molhands_bench.robustness import (
    INDEX_BASE_TASK_IDS,
    audit_robustness_tasks,
    displayed_index_arguments,
    generate_robustness_tasks,
    verify_robustness_tasks,
    write_robustness_tasks,
)
from molhands import MolHands


def test_robustness_suite_is_balanced_and_deterministic() -> None:
    first = generate_robustness_tasks()
    second = generate_robustness_tasks()

    assert [task.task_id for task in first] == [
        task.task_id for task in second
    ]
    audit = audit_robustness_tasks(first)
    assert audit["task_count"] == 54
    assert audit["paraphrase_tasks"] == 36
    assert audit["index_perturbation_tasks"] == 18
    assert audit["index_source_tasks"] == len(INDEX_BASE_TASK_IDS)


def test_index_perturbation_changes_explicit_ids_but_preserves_target() -> None:
    tasks = generate_robustness_tasks()
    index_tasks = [
        task
        for task in tasks
        if "robustness:index-permutation" in task.tags
    ]

    assert index_tasks
    assert all("atom_index" in task.instruction for task in index_tasks)
    assert all(task.oracle.expected_smiles for task in index_tasks)


def test_robustness_lock_can_be_written_and_verified(tmp_path) -> None:
    task_path = tmp_path / "robustness.jsonl"
    lock_path = tmp_path / "robustness.lock.json"

    written = write_robustness_tasks(task_path, lock_path=lock_path)
    verified = verify_robustness_tasks(task_path, lock_path=lock_path)

    assert written["task_set_sha256"] == verified["task_set_sha256"]
    assert verified["task_count"] == 54


def test_displayed_index_is_translated_before_execution() -> None:
    tasks = generate_robustness_tasks()
    task = next(
        item
        for item in tasks
        if item.task_id
        == "robustness-index-1701-holdout-electrolyte-primary-atom-2"
    )
    displayed = displayed_index_arguments(task, task.operation_arguments)
    assert displayed["atom_index"] != task.operation_arguments["atom_index"]

    with tempfile.TemporaryDirectory() as directory:
        editor = MolHands(
            profile="general",
            state_dir=Path(directory),
            enforce_profile=False,
        )
        parent = editor.register_reference(task.parent_smiles[0])
        submission, trace = _execute_action(
            editor,
            {
                "action": task.operation,
                "arguments": {
                    "candidate_id": parent.candidate_id,
                    **displayed,
                },
            },
            step=1,
            task=task,
        )

    assert trace.status == "candidate"
    assert submission.structures
    assert submission.structures[0] in task.oracle.expected_smiles


def test_context_exposes_alias_indices() -> None:
    tasks = generate_robustness_tasks()
    task = next(
        item
        for item in tasks
        if item.task_id
        == "robustness-index-1701-holdout-electrolyte-primary-atom-2"
    )
    context, _editor, temporary = build_task_context(
        task,
        include_templates=False,
    )
    temporary.cleanup()

    assert "interface aliases" in context["parents"][0]["context_note"]
