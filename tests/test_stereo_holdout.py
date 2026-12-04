from __future__ import annotations

from benchmarks.molhands_bench.runner import run_baseline
from benchmarks.molhands_bench.stereochemistry import (
    DEFAULT_STEREO_LOCK_PATH,
    DEFAULT_STEREO_TASK_PATH,
    verify_stereo_tasks,
)
from benchmarks.molhands_bench.tasks import load_tasks


def test_stereo_holdout_is_frozen_and_balanced() -> None:
    audit = verify_stereo_tasks(
        DEFAULT_STEREO_TASK_PATH,
        lock_path=DEFAULT_STEREO_LOCK_PATH,
    )
    assert audit["tasks"] == 15
    assert audit["structure_tasks"] == 10
    assert audit["rejection_tasks"] == 5
    assert audit["operations"] == [
        "clear_atom_stereocenter",
        "invert_atom_stereocenter",
        "set_atom_stereocenter",
    ]


def test_stereo_holdout_direct_and_negative_baselines() -> None:
    tasks = load_tasks(DEFAULT_STEREO_TASK_PATH)
    direct = run_baseline(tasks, "molhands_direct")
    parent = run_baseline(tasks, "parent")
    shuffled = run_baseline(tasks, "shuffled")
    invalid = run_baseline(tasks, "invalid")

    assert sum(result.semantic_success for result in direct) == 15
    assert not any(result.semantic_success for result in parent)
    assert not any(result.semantic_success for result in shuffled)
    assert not any(result.semantic_success for result in invalid)
