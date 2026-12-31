import tempfile
from collections import Counter
from pathlib import Path

from rdkit import Chem

from benchmarks.molhands_bench.followup_suites import (
    SIZE_BINS,
    generate_mixed_trajectory_tasks,
    generate_size_balanced_tasks,
)
from benchmarks.molhands_bench.multistep import execute_multistep_task
from molhands import MolHands


def test_size_balanced_suite_has_equal_cells() -> None:
    tasks = generate_size_balanced_tasks()

    assert len(tasks) == 48
    parents = {
        Chem.MolToSmiles(Chem.MolFromSmiles(smiles))
        for task in tasks
        for smiles in task.parent_smiles
    }
    assert len(parents) == 16
    counts = Counter(
        (
            next(
                tag.split(":", 1)[1]
                for tag in task.tags
                if tag.startswith("size-bin:")
            ),
            task.family,
        )
        for task in tasks
    )
    for bin_label, _minimum, _maximum in SIZE_BINS:
        assert counts[(bin_label, "atom_edit")] == 4
        assert counts[(bin_label, "bond_edit")] == 4
        assert counts[(bin_label, "substructure_replace")] == 4


def test_mixed_trajectory_suite_and_long_direct_execution() -> None:
    tasks = generate_mixed_trajectory_tasks()

    assert len(tasks) == 24
    assert sorted({len(task.steps) for task in tasks}) == [2, 4, 6, 8]
    assert all(
        task.oracle.expected_smiles == task.steps[-1].expected_smiles
        for task in tasks
    )
    operations = {
        step.operation
        for task in tasks
        for step in task.steps
    }
    assert operations == {
        "invert_atom_stereocenter",
        "mutate_atom",
        "replace_substructure",
    }

    task = next(task for task in tasks if len(task.steps) == 8)
    with tempfile.TemporaryDirectory(prefix="molhands-long-step-") as workdir:
        editor = MolHands(
            profile="general",
            state_dir=Path(workdir),
            enforce_profile=False,
        )
        parent = editor.register_reference(task.parent_smiles[0])
        final = execute_multistep_task(task, editor, parent)
        assert final.canonical_smiles in task.oracle.expected_smiles
