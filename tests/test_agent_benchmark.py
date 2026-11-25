from __future__ import annotations

from benchmarks.agent_hallucination import TASKS, _benzothiophene


def test_agent_benchmark_tasks_have_unique_ids_and_oracles() -> None:
    assert len(TASKS) >= 5
    assert len({task.task_id for task in TASKS}) == len(TASKS)
    for task in TASKS:
        assert task.instruction
        assert task.parent_smiles
        assert task.expected


def test_benchmark_benzothiophene_oracle_uses_the_correct_atom_count() -> None:
    assert _benzothiophene("c1ccc2sccc2c1") is True
    assert _benzothiophene("C1=CC=C(C=C1)C2=CC=CS2") is False


def test_agent_benchmark_nonperipheral_oracle_distinguishes_aromatic_isomers() -> None:
    nonperipheral = next(
        task for task in TASKS if task.task_id == "nonperipheral-pyridazine"
    )
    assert nonperipheral.oracle("C1=CN2C=CC=CN2C=C1") is True
    assert nonperipheral.oracle("c1cc2ccnnc2nn1") is False
