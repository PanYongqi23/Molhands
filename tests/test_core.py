from __future__ import annotations

from pathlib import Path

import pytest

from molhands import MolHands
from molhands.chemistry import molecule_diff, structural_inventory, validate_smiles
from molhands.errors import (
    CommitRejectedError,
    InvalidStructureError,
    OperationFailedError,
)


def test_validation_returns_canonical_identity() -> None:
    report = validate_smiles("OCC")
    assert report.valid is True
    assert report.canonical_smiles == "CCO"
    assert report.smiles_sha256
    assert report.single_component is True


def test_invalid_and_disconnected_structures_are_rejected(tmp_path: Path) -> None:
    editor = MolHands(state_dir=tmp_path)
    with pytest.raises(InvalidStructureError):
        editor.register_reference("not-a-smiles")
    with pytest.raises(InvalidStructureError):
        editor.register_reference("CCO.CC")


def test_reference_cannot_enter_formal_batch(tmp_path: Path) -> None:
    editor = MolHands(state_dir=tmp_path)
    reference = editor.register_reference("c1ccccc1")
    with pytest.raises(CommitRejectedError, match="reference-only"):
        editor.commit_batch([reference.candidate_id])


def test_graph_diff_reports_local_chemistry_change() -> None:
    report = molecule_diff("c1ccccc1", "c1ccncc1")
    assert report["changed"] is True
    assert report["removed_atoms"] == {"C": 1}
    assert report["added_atoms"] == {"N": 1}
    assert report["parent_ring_count"] == report["child_ring_count"] == 1


def test_atom_and_bond_operations_create_committable_candidates(tmp_path: Path) -> None:
    editor = MolHands(state_dir=tmp_path)
    reference = editor.register_reference("c1ccccc1")
    pyridine = editor.mutate_atom(
        reference.candidate_id,
        atom_index=0,
        new_element="N",
    )
    assert pyridine.canonical_smiles == "c1ccncc1"
    batch = editor.commit_batch([pyridine.candidate_id])
    assert batch.candidate_ids == [pyridine.candidate_id]


def test_inspect_candidate_exposes_stable_atom_and_bond_indices(tmp_path: Path) -> None:
    editor = MolHands(state_dir=tmp_path)
    reference = editor.register_reference("c1ccncc1")
    inspected = editor.inspect_candidate(reference.candidate_id)

    atoms = inspected["structure"]["atoms"]
    bonds = inspected["structure"]["bonds"]
    assert atoms[0]["atom_index"] == 0
    assert {atom["atom_index"] for atom in atoms} == set(range(len(atoms)))
    assert any(atom["element"] == "N" for atom in atoms)
    assert bonds[0]["begin_atom_index"] in {
        atom["atom_index"] for atom in atoms
    }
    assert structural_inventory("CCO")["atoms"][1]["element"] == "C"


def test_failed_replacement_explains_fragment_valence_error(tmp_path: Path) -> None:
    editor = MolHands(state_dir=tmp_path)
    reference = editor.register_reference("CCO")

    with pytest.raises(OperationFailedError) as caught:
        editor.replace_substructure(
            reference.candidate_id,
            old_smarts="[OX2H1]",
            new_fragment_smiles="[N]",
        )

    message = str(caught.value)
    assert "unpaired electron" in message
    assert "new_fragment_smiles='[N]'" in message
    assert "instead of [N]" in message


def test_a_committed_candidate_cannot_consume_another_batch_slot(tmp_path: Path) -> None:
    editor = MolHands(state_dir=tmp_path)
    reference = editor.register_reference("c1ccccc1")
    pyridine = editor.mutate_atom(
        reference.candidate_id,
        atom_index=0,
        new_element="N",
    )
    editor.commit_batch([pyridine.candidate_id])

    with pytest.raises(CommitRejectedError, match="already appears in a committed batch"):
        editor.commit_batch([pyridine.candidate_id])
    assert len(editor.list_batches()) == 1


def test_reference_registration_is_idempotent(tmp_path: Path) -> None:
    editor = MolHands(state_dir=tmp_path)
    first = editor.register_reference("c1ccccc1")
    second = editor.register_reference("C1=CC=CC=C1")
    assert second.candidate_id == first.candidate_id
