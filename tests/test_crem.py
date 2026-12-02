from __future__ import annotations

from pathlib import Path

from molhands import MolHands


def test_default_crem_library_can_generate_a_fragment_mutation(tmp_path: Path) -> None:
    editor = MolHands(state_dir=tmp_path)
    reference = editor.register_reference("Cc1ccccc1")
    candidates = editor.mutate_fragment(
        reference.candidate_id,
        limit=3,
        seed=7,
        max_size=6,
    )
    assert candidates
    assert 1 < len(candidates) <= 3
    assert all(candidate.operation == "mutate_fragment" for candidate in candidates)
    assert all(candidate.parent_candidate_ids == [reference.candidate_id] for candidate in candidates)
