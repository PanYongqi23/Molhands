from __future__ import annotations

from pathlib import Path

import pytest
from rdkit import Chem

from molhands import MolHands
from molhands.errors import InvalidStructureError


def test_tetrahedral_stereocenter_inventory_and_inversion(tmp_path: Path) -> None:
    editor = MolHands(state_dir=tmp_path)
    parent = editor.register_reference("C[C@H](O)F", label="stereo:parent")

    inspected = editor.inspect_candidate(parent.candidate_id)
    center = inspected["structure"]["atoms"][1]
    assert center["stereocenter"] is True
    assert center["cip_code"] == "R"
    assert parent.validation.stereocenter_count == 1

    child = editor.invert_atom_stereocenter(parent.candidate_id, atom_index=1)
    assert child.canonical_smiles == "C[C@@H](O)F"
    assert child.provenance["before_cip"] == "R"
    assert child.provenance["after_cip"] == "S"
    assert child.parent_candidate_ids == [parent.candidate_id]

    diff = editor.compare_candidates(parent.candidate_id, child.candidate_id)
    assert diff["stereo_changed"] is True
    assert diff["stereo_changes"]["atom_centers"] == [
        {"atom_index": 1, "before": "R", "after": "S"}
    ]
    assert diff["added_atoms"] == {}
    assert diff["removed_atoms"] == {}


def test_stereocenter_can_be_set_to_r_or_s_and_cleared(tmp_path: Path) -> None:
    parent_editor = MolHands(state_dir=tmp_path / "parent")
    parent = parent_editor.register_reference("C[C@H](O)F")

    r_editor = MolHands(state_dir=tmp_path / "r")
    r_parent = r_editor.register_reference("C[C@@H](O)F")
    r_candidate = r_editor.set_atom_stereocenter(
        r_parent.candidate_id,
        atom_index=1,
        configuration="R",
    )
    assert Chem.FindMolChiralCenters(
        Chem.MolFromSmiles(r_candidate.canonical_smiles),
        includeUnassigned=False,
    ) == [(1, "R")]

    s_editor = MolHands(state_dir=tmp_path / "s")
    s_parent = s_editor.register_reference("C[C@H](O)F")
    s_candidate = s_editor.set_atom_stereocenter(
        s_parent.candidate_id,
        atom_index=1,
        configuration="s",
    )
    assert s_candidate.provenance["before_cip"] == "R"
    assert s_candidate.provenance["after_cip"] == "S"

    cleared = parent_editor.clear_atom_stereocenter(
        parent.candidate_id,
        atom_index=1,
    )
    assert Chem.FindMolChiralCenters(
        Chem.MolFromSmiles(cleared.canonical_smiles),
        includeUnassigned=False,
    ) == []
    assert cleared.validation.stereocenter_count == 0


def test_unassigned_potential_stereocenter_can_be_configured(tmp_path: Path) -> None:
    editor = MolHands(state_dir=tmp_path)
    parent = editor.register_reference("CC(O)F")
    center = editor.inspect_candidate(parent.candidate_id)["structure"]["atoms"][1]
    assert center["stereocenter"] is False
    assert center["potential_stereocenter"] is True

    candidate = editor.set_atom_stereocenter(
        parent.candidate_id,
        atom_index=1,
        configuration="R",
    )
    assert candidate.canonical_smiles == "C[C@H](O)F"
    assert candidate.provenance["before_cip"] is None
    assert candidate.provenance["after_cip"] == "R"


def test_stereocenter_operations_fail_closed(tmp_path: Path) -> None:
    editor = MolHands(state_dir=tmp_path)
    achiral = editor.register_reference("c1ccccc1")
    chiral = editor.register_reference("C[C@H](O)F")

    with pytest.raises(InvalidStructureError, match="no assigned"):
        editor.invert_atom_stereocenter(achiral.candidate_id, atom_index=0)
    with pytest.raises(InvalidStructureError, match="not a tetrahedral stereocenter"):
        editor.set_atom_stereocenter(
            achiral.candidate_id,
            atom_index=0,
            configuration="R",
        )
    with pytest.raises(InvalidStructureError, match="must be R or S"):
        editor.set_atom_stereocenter(
            chiral.candidate_id,
            atom_index=1,
            configuration="X",
        )
    with pytest.raises(InvalidStructureError, match="already has"):
        editor.set_atom_stereocenter(
            chiral.candidate_id,
            atom_index=1,
            configuration="R",
        )
    with pytest.raises(InvalidStructureError, match="outside"):
        editor.clear_atom_stereocenter(chiral.candidate_id, atom_index=99)
