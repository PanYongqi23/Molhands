from __future__ import annotations

from pathlib import Path

import pytest

from molhands import MolHands
from molhands.errors import InvalidStructureError, OperationFailedError
from molhands.templates import tagged_fragment

pytest.importorskip("molcano.converter")


def test_decompose_and_fuse_naphthalene_round_trip(
    tmp_path: Path,
    chance_crem_db: Path,
) -> None:
    editor = MolHands(
        profile="chance",
        state_dir=tmp_path,
        crem_db=chance_crem_db,
    )
    reference = editor.register_reference("c1ccc2ccccc2c1")

    fragments = editor.decompose_structure(reference.candidate_id)
    assert len(fragments) == 2
    assert all(":" in fragment for fragment in fragments)

    # Assembling the unchanged fragments produces the reference itself, which is
    # correctly rejected as a duplicate formal candidate.
    from molhands.errors import OperationFailedError

    try:
        editor.fuse_fragments(
            fragments,
            parent_candidate_ids=[reference.candidate_id],
        )
    except OperationFailedError as exc:
        assert "no new" in str(exc)
    else:
        raise AssertionError("unchanged fused structure should not become a new candidate")


def test_molcano_builds_a_genuinely_new_fused_ring_topology(
    tmp_path: Path,
    chance_crem_db: Path,
) -> None:
    editor = MolHands(
        profile="chance",
        state_dir=tmp_path,
        crem_db=chance_crem_db,
    )
    health = editor.health()
    molcano = next(backend for backend in health.backends if backend.name == "molcano")
    assert health.ready is True
    assert molcano.available is True
    assert molcano.required is True

    fragments = [
        "[c:1]1[c:2]cccc1",
        "[c:1]1[c:2]cc[c:3][c:4]1",
        "[c:3]1[c:4]cccc1",
    ]

    candidate = editor.fuse_fragments(fragments)
    assert candidate.canonical_smiles == "c1ccc2c(c1)ccc1ccccc12"
    assert candidate.molecular_formula == "C14H10"
    assert candidate.validation.ring_count == 3
    assert candidate.validation.aromatic_ring_count == 3
    assert candidate.backend == "molcano"
    assert candidate.provenance["assembly"] == "shared_atom_map_overlap"
    assert candidate.provenance["fragments"] == fragments

    batch = editor.commit_batch([candidate.candidate_id])
    assert batch.candidate_ids == [candidate.candidate_id]


def test_molcano_rejects_invalid_or_unassemblable_fragments(
    tmp_path: Path,
    chance_crem_db: Path,
) -> None:
    editor = MolHands(
        profile="chance",
        state_dir=tmp_path,
        crem_db=chance_crem_db,
    )

    with pytest.raises(InvalidStructureError, match="not valid MOLCANO notation"):
        editor.fuse_fragments(["[c:1]1[c:2]cccc1", "not-a-fragment"])

    with pytest.raises(InvalidStructureError, match="connected set of junction tags"):
        editor.fuse_fragments(["[c:1]1[c:2]cccc1", "[c:3]1[c:4]cccc1"])

    benzene_edge = editor.templates.get("benzene").fusion_edges[0]
    pyridine_cn_edge = next(
        edge
        for edge in editor.templates.get("pyridine").fusion_edges
        if sorted(edge.atoms) == ["C", "N"]
    )
    with pytest.raises(OperationFailedError, match="did not merge every input"):
        editor.fuse_fragments(
            [
                tagged_fragment("c1ccccc1", benzene_edge),
                tagged_fragment("c1ccncc1", pyridine_cn_edge),
            ]
        )
