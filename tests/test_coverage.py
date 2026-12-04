from __future__ import annotations

from benchmarks.molhands_bench.coverage import (
    DEFAULT_COVERAGE_LOCK_PATH,
    DEFAULT_COVERAGE_TASK_PATH,
    verify_coverage_tasks,
)


def test_all_feature_hidden_matrix_is_frozen_and_complete() -> None:
    audit = verify_coverage_tasks(
        DEFAULT_COVERAGE_TASK_PATH,
        lock_path=DEFAULT_COVERAGE_LOCK_PATH,
    )
    assert audit["task_count"] == 70
    assert audit["families"] == {
        "atom_edit": 7,
        "bond_edit": 7,
        "fused_ring": 12,
        "multistep": 15,
        "reject": 7,
        "stereo_edit": 15,
        "substructure_replace": 7,
    }
    assert audit["task_set_sha256"] == (
        "3814afa1d7994f4d1b0a35c8f5463569b140790a7b902161cde3f76cd54915b6"
    )
