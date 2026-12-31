"""Tests for figure-specific evidence derived from frozen model runs."""

from __future__ import annotations

from pathlib import Path

from benchmarks.molhands_bench.paper_evidence import (
    build_domain_evidence,
    build_failure_evidence,
    build_multistep_evidence,
    load_run_records,
)
from benchmarks.molhands_bench.tasks import load_tasks
from scripts.build_frontier_evidence import build_frontier_evidence

ROOT = Path(__file__).resolve().parents[1]
PUBLICATION_ROOT = (
    ROOT
    / "benchmarks"
    / "results"
    / "model_suites"
    / "paper_ablation_20261215_semantic_rejection"
)
TASKS = load_tasks(
    ROOT / "benchmarks" / "molhands_bench" / "data" / "test_coverage_tasks.jsonl"
)


def _publication_records():
    paths = sorted(PUBLICATION_ROOT.glob("*/seed-*/results.json"))
    return load_run_records(paths)


def test_failure_transition_is_complete_and_balanced() -> None:
    evidence = build_failure_evidence(_publication_records(), TASKS)

    assert sum(
        row["count"] for row in evidence["transition_counts"]
    ) == 630
    taxonomy = evidence["valid_wrong_taxonomy"]
    assert sum(taxonomy["freeform"].values()) == 190
    assert sum(taxonomy["rdkit_mcp"].values()) == 260
    assert sum(taxonomy["molhands"].values()) == 2


def test_multistep_map_contains_all_tasks_and_models() -> None:
    evidence = build_multistep_evidence(_publication_records(), TASKS)

    assert len(evidence["tasks"]) == 15
    assert evidence["models"] == [
        "DeepSeek-V4.1-Flash",
        "Qwen3.8-Flash",
        "GLM-4-FlashX",
    ]
    assert all(
        set(row["models"]) == set(evidence["models"])
        for row in evidence["tasks"]
    )


def test_domain_evidence_covers_real_molecule_groups() -> None:
    evidence = build_domain_evidence(_publication_records(), TASKS)

    assert evidence["domains"] == [
        "electrolyte",
        "lipid",
        "natural_product",
        "nfa",
        "peptide",
        "sugar",
        "tadf",
    ]
    assert all(
        evidence["cells"]["molhands"][domain]["total"] > 0
        for domain in evidence["domains"]
    )


def test_capability_frontier_evidence_has_comparable_tiers() -> None:
    evidence = build_frontier_evidence()
    tiers = {tier["tier"]: tier for tier in evidence["tiers"]}
    assert tiers["local_structure"]["task_count"] == 21
    assert tiers["fused_ring"]["arms"]["molhands"]["success"] == 12
    assert tiers["stereo_exact"]["arms"]["freeform"]["success"] == 10
    assert tiers["multistep"]["arms"]["rdkit_code"]["success"] == 11
    assert set(tiers["multistep"]["arms"]) == {"rdkit_code", "molhands"}
    assert evidence["external_workflow_check"]["arms"]["freeform"] == {
        "success": 9,
        "total": 9,
    }
