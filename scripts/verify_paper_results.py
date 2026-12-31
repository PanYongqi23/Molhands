"""Recompute the headline results from saved runs without a model API."""

import json
from collections import Counter
from pathlib import Path

from benchmarks.molhands_bench.followup_analysis import replay_molhands_records
from benchmarks.molhands_bench.public_downstream import verify_public_downstream_suite
from benchmarks.molhands_bench.tasks import load_tasks

ROOT = Path(__file__).resolve().parents[1]
SUITES = ROOT / "benchmarks/results/model_suites"
DATA = ROOT / "benchmarks/molhands_bench/data"


def load_suite(name):
    return [
        json.loads(path.read_text(encoding="utf-8"))
        for path in sorted((SUITES / name).glob("*/seed-*/results.json"))
    ]


def check_counts(payloads, expected):
    seen, exact = Counter(), Counter()
    for payload in payloads:
        for run in payload["runs"]:
            arm = run["arm"]
            seen[arm] += 1
            exact[arm] += int(run["evaluation"]["semantic_success"])
    for arm, target in expected.items():
        result = exact[arm], seen[arm]
        print(f"{arm}: {result[0]}/{result[1]}")
        if result != target:
            raise ValueError(f"Unexpected count for {arm}, expected {target}")


def main():
    primary = load_suite("paper_ablation_20261215_semantic_rejection")
    print("Primary matrix")
    check_counts(primary, {"molhands": (597, 630), "rdkit_mcp": (301, 630), "freeform": (250, 630)})
    print("Fused rings")
    check_counts(load_suite("fusion_generalization_20261217"), {"molhands": (162, 162)})
    print("OPV-DB")
    audit = verify_public_downstream_suite()
    runs = load_suite("public_downstream_20261218")
    for run in runs:
        if run["manifest"]["task_set_sha256"] != audit["task_set_sha256"]:
            raise ValueError("OPV-DB task set differs from recorded input")
    check_counts(
        runs,
        {
            "molhands": (120, 120),
            "typed_tools": (120, 120),
            "rdkit_mcp": (117, 120),
            "freeform": (67, 120),
        },
    )
    print("Replaying MolHands actions")
    result = replay_molhands_records(
        payloads=primary, tasks=load_tasks(DATA / "test_coverage_tasks.jsonl")
    )
    print(f"{result['matched']}/{result['records']} matched, {result['traces']} traces")
    if (result["matched"], result["records"], result["traces"]) != (630, 630, 976):
        raise ValueError("Replay differs from the archived experiment")


if __name__ == "__main__":
    main()
