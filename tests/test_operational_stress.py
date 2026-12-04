from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from rdkit import Chem

from benchmarks.molhands_bench.models import Task
from benchmarks.molhands_bench.tasks import DEFAULT_TEST_TASK_PATH, load_tasks
from molhands import MolHands
from molhands.errors import BackendUnavailableError, OperationFailedError


def _holdout_task(task_id: str) -> Task:
    return next(
        task for task in load_tasks(DEFAULT_TEST_TASK_PATH) if task.task_id == task_id
    )


def _execute_task(task: Task, state_dir: Path | None = None) -> Any:
    editor = MolHands(
        profile="general",
        state_dir=state_dir,
        enforce_profile=False,
    )
    parents = [
        editor.register_reference(smiles, label="stress:parent")
        for smiles in task.parent_smiles
    ]
    arguments = dict(task.operation_arguments)
    if task.operation in {
        "mutate_atom",
        "change_bond",
        "replace_substructure",
        "fuse_candidate_with_template",
    }:
        arguments["candidate_id"] = parents[0].candidate_id
    return getattr(editor, task.operation)(**arguments)


def test_multi_step_edits_preserve_candidate_lineage_and_commit(
    tmp_path: Path,
) -> None:
    editor = MolHands(state_dir=tmp_path)
    parent = editor.register_reference("c1ccccc1")
    first = editor.mutate_atom(
        parent.candidate_id,
        atom_index=0,
        new_element="N",
    )
    second = editor.mutate_atom(
        first.candidate_id,
        atom_index=0,
        new_element="N",
    )
    assert second.parent_candidate_ids == [first.candidate_id]
    assert first.parent_candidate_ids == [parent.candidate_id]
    batch = editor.commit_batch([second.candidate_id])
    assert batch.candidate_ids == [second.candidate_id]


def test_crem_growth_and_linking_are_available_when_database_is_configured(
    tmp_path: Path,
) -> None:
    configured = MolHands(profile="general", enforce_profile=False)
    editor = MolHands(
        profile="general",
        state_dir=tmp_path,
        crem_db=configured.crem.db_path,
        enforce_profile=False,
    )
    toluene = editor.register_reference("Cc1ccccc1")
    grown = editor.grow_fragment(
        toluene.candidate_id,
        limit=2,
        seed=19,
        max_atoms=3,
    )
    assert grown
    assert all(candidate.operation == "grow_fragment" for candidate in grown)

    benzene = editor.register_reference("c1ccccc1", label="left")
    pyridine = editor.register_reference("c1ccncc1", label="right")
    try:
        linked = editor.link_candidates(
            benzene.candidate_id,
            pyridine.candidate_id,
            limit=2,
            seed=23,
            max_atoms=6,
        )
    except OperationFailedError:
        pytest.skip("configured CReM database has no applicable linker")
    assert linked
    assert all(candidate.operation == "link_fragments" for candidate in linked)


def test_crem_ring_closure_fails_closed_on_v0_database(tmp_path: Path) -> None:
    configured = MolHands(profile="general", enforce_profile=False)
    editor = MolHands(
        profile="general",
        state_dir=tmp_path,
        crem_db=configured.crem.db_path,
        enforce_profile=False,
    )
    reference = editor.register_reference("CCN")
    try:
        version = int(editor.crem.database_info()["version"])
    except BackendUnavailableError:
        pytest.skip("CReM fragment database is not configured")
    if version >= 1:
        candidates = editor.make_cycle(
            reference.candidate_id,
            limit=2,
            seed=29,
            ring_size_min=5,
            ring_size_max=6,
        )
        assert candidates
    else:
        with pytest.raises(BackendUnavailableError, match="requires a v1"):
            editor.make_cycle(
                reference.candidate_id,
                limit=2,
                seed=29,
                ring_size_min=5,
                ring_size_max=6,
            )


def test_chiral_sugar_edit_preserves_defined_stereocentres(tmp_path: Path) -> None:
    task = _holdout_task("holdout-sugar-primary-replace")
    candidates = _execute_task(task, tmp_path)
    assert isinstance(candidates, list) and candidates
    parent = Chem.MolFromSmiles(task.parent_smiles[0])
    child = Chem.MolFromSmiles(candidates[0].canonical_smiles)
    assert parent is not None and child is not None
    parent_centres = Chem.FindMolChiralCenters(parent, includeUnassigned=False)
    child_centres = Chem.FindMolChiralCenters(child, includeUnassigned=False)
    assert parent_centres
    assert len(child_centres) >= len(parent_centres) - 1


def test_charged_lipid_edit_preserves_formal_charge_sites(tmp_path: Path) -> None:
    task = next(
        task
        for task in load_tasks(DEFAULT_TEST_TASK_PATH)
        if task.task_id.startswith("holdout-lipid-secondary-bond")
    )
    candidate = _execute_task(task, tmp_path)
    parent = Chem.MolFromSmiles(task.parent_smiles[0])
    child = Chem.MolFromSmiles(candidate.canonical_smiles)
    assert parent is not None and child is not None
    assert sum(abs(atom.GetFormalCharge()) for atom in child.GetAtoms()) == sum(
        abs(atom.GetFormalCharge()) for atom in parent.GetAtoms()
    )
