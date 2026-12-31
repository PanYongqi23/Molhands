"""Build figure-specific evidence from the frozen publication artifacts."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from benchmarks.molhands_bench.paper_evidence import (
    build_paper_evidence,
    render_evidence_report,
)
from benchmarks.molhands_bench.tasks import load_tasks

RESULTS = ROOT / "benchmarks" / "results"
PUBLICATION_SUITE = (
    RESULTS
    / "model_suites"
    / "paper_ablation_20261215_semantic_rejection"
)
TASKS = (
    ROOT
    / "benchmarks"
    / "molhands_bench"
    / "data"
    / "test_coverage_tasks.jsonl"
)
ROBUSTNESS_TASKS = (
    ROOT
    / "benchmarks"
    / "molhands_bench"
    / "data"
    / "test_robustness_tasks.jsonl"
)


def _default_publication_runs() -> list[Path]:
    return sorted(
        PUBLICATION_SUITE.glob("*/seed-*/results.json")
    )


def _default_base_runs() -> list[Path]:
    primary = sorted(
        PUBLICATION_SUITE.glob("*/seed-0/results.json")
    )
    gpt = sorted(
        (
            RESULTS
            / "model_suites"
            / "all_features_all_models_20261203"
            / "gpt"
        ).glob("*/seed-0/results.json")
    )
    return [*primary, *gpt]


def _default_robustness_runs() -> list[Path]:
    return sorted(
        (
            RESULTS
            / "model_suites"
        ).glob("robustness_*_20261208/*/seed-0/results.json")
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "reports" / "release_assets" / "paper_evidence.json",
    )
    parser.add_argument(
        "--markdown-output",
        type=Path,
        default=ROOT / "docs" / "ROBUSTNESS_AND_FAILURE_EVIDENCE.md",
    )
    args = parser.parse_args()
    publication_runs = _default_publication_runs()
    robustness_runs = _default_robustness_runs()
    base_runs = _default_base_runs()
    expected_models = {
        "DeepSeek-V4.1-Flash",
        "Qwen3.8-Flash",
        "GLM-4-FlashX",
        "gpt-5.5",
        "gpt-5.6-luna",
    }
    observed = {
        json.loads(path.read_text(encoding="utf-8"))["manifest"]["model"]
        for path in robustness_runs
    }
    if observed != expected_models:
        raise ValueError(
            "robustness runs are incomplete: expected "
            f"{sorted(expected_models)}, got {sorted(observed)}"
        )
    payload = build_paper_evidence(
        publication_runs=publication_runs,
        robustness_runs=robustness_runs,
        base_runs=base_runs,
        tasks=load_tasks(TASKS),
        robustness_tasks=load_tasks(ROBUSTNESS_TASKS),
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.write_text(
        render_evidence_report(payload),
        encoding="utf-8",
    )
    print(args.output)


if __name__ == "__main__":
    main()
