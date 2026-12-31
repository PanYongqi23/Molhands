from __future__ import annotations

from benchmarks.molhands_bench.models import OracleSpec, Task
from benchmarks.molhands_bench.paper_analysis import analyze_runs, render_report


def _task() -> Task:
    return Task(
        task_id="paper-task",
        family="atom_edit",
        difficulty="easy",
        instruction="Change carbon to nitrogen.",
        parent_smiles=["c1ccccc1"],
        operation="mutate_atom",
        operation_arguments={"atom_index": 0, "new_element": "N"},
        oracle=OracleSpec(kind="exact", expected_smiles=["c1ccncc1"]),
    )


def _run(*, arm: str, success: bool, claimed_change: str | None) -> dict:
    return {
        "task_id": "paper-task",
        "family": "atom_edit",
        "model": "test-model",
        "arm": arm,
        "seed": 0,
        "submission": {
            "outcome": "structure",
            "structures": ["c1ccccc1" if not success else "c1ccncc1"],
            "claimed_change": claimed_change,
        },
        "evaluation": {"semantic_success": success},
        "metadata": {
            "input_tokens": 100,
            "output_tokens": 20,
            "call_count": 1,
            "estimated_cost": 0.001,
        },
    }


def test_publication_analysis_measures_claim_parent_gap_and_paired_gain() -> None:
    payload = analyze_runs(
        [
            {
                "manifest": {"task_set_sha256": "test"},
                "runs": [
                    _run(
                        arm="freeform",
                        success=False,
                        claimed_change="Changed one carbon to nitrogen.",
                    ),
                    _run(
                        arm="molhands",
                        success=True,
                        claimed_change=None,
                    ),
                ],
            }
        ],
        tasks=[_task()],
        bootstrap_iterations=100,
    )
    freeform = payload["aggregates"]["test-model"]["freeform"]
    assert freeform["claim_status"]["claimed_parent_unchanged"] == 1
    assert freeform["claimed_parent_unchanged_rate"] == 1.0
    complexity = payload["complexity_analysis"]
    assert complexity["metric"] == "maximum parent heavy-atom count"
    assert complexity["tasks"]["paper-task"]["parent_heavy_atoms"] == 6
    assert complexity["bins"][0]["label"] == "<=6"
    assert complexity["bins"][0]["task_count"] == 1
    assert complexity["overall"]["arms"]["molhands"]["success"] == 1
    local_control = complexity["local_edit_control"]
    assert local_control["families"] == [
        "atom_edit",
        "bond_edit",
        "substructure_replace",
    ]
    assert [cell["label"] for cell in local_control["bins"]] == [
        "3--10",
        "11--30",
        "31--80",
        "81--140",
    ]
    assert local_control["bins"][0]["task_count"] == 1
    assert local_control["bins"][0]["arms"]["molhands"]["success"] == 1
    assert (
        local_control["tasks"]["paper-task"]["arms"]["molhands"]["success"]
        == 1
    )
    paired = payload["paired_differences"]["test-model"]["freeform"]
    assert paired["mean_difference"] == 1.0
    assert paired["full_only"] == 1
    assert "Claim-structure consistency" in render_report(payload)
    assert "Molecular complexity" in render_report(payload)
    assert "Size-controlled local-edit view" in render_report(payload)
