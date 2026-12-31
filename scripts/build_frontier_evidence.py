"""Build the GPT-6.2-SOL capability-frontier evidence table."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from benchmarks.molhands_bench.tasks import load_tasks

DATA = ROOT / "benchmarks" / "molhands_bench" / "data"
RUN_ROOT = (
    ROOT
    / "benchmarks"
    / "results"
    / "model_suites"
    / "kill_test_gpt62sol_semantic_rejection_20261215"
)
SOURCED_ROOT = (
    ROOT
    / "benchmarks"
    / "results"
    / "model_suites"
    / "sourced_workflows_gpt62sol_chat_20261215"
    / "gpt-6_2-sol"
)
DEFAULT_OUTPUT = (
    ROOT / "reports" / "release_assets" / "frontier_gpt62sol.json"
)

TIER_SPECS = {
    "local_structure": {
        "label": "Local structural edits",
        "tasks": DATA / "test_tasks.jsonl",
        "runs": [RUN_ROOT / "local" / "results.json"],
        "exclude_oracle_reject": True,
    },
    "fused_ring": {
        "label": "Fused-ring construction",
        "tasks": DATA / "test_ring_fusion_tasks.jsonl",
        "runs": [
            RUN_ROOT / "ring_primary" / "results.json",
            RUN_ROOT / "ring_code" / "results.json",
            RUN_ROOT / "ring_mcp" / "results.json",
        ],
        "exclude_oracle_reject": False,
    },
    "stereo_exact": {
        "label": "Exact stereochemical edits",
        "tasks": DATA / "test_stereo_tasks.jsonl",
        "runs": [
            RUN_ROOT / "stereo_primary" / "results.json",
            RUN_ROOT / "stereo_code" / "results.json",
            RUN_ROOT / "stereo_mcp" / "results.json",
        ],
        "exclude_oracle_reject": True,
    },
    "multistep": {
        "label": "Two- and three-step construction",
        "tasks": DATA / "test_multistep_tasks.jsonl",
        "runs": [
            RUN_ROOT / "multistep_primary" / "results.json",
            RUN_ROOT / "multistep_code" / "results.json",
        ],
        "exclude_oracle_reject": False,
        "arms": ["rdkit_code", "molhands"],
    },
}

ARM_ORDER = ["freeform", "checked", "rdkit_code", "rdkit_mcp", "molhands"]


def _relative(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def _records(paths: list[Path]) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for path in paths:
        payload = json.loads(path.read_text(encoding="utf-8"))
        records.extend(payload.get("runs", []))
    return records


def build_frontier_evidence() -> dict[str, Any]:
    tiers: list[dict[str, Any]] = []
    for tier_name, spec in TIER_SPECS.items():
        tasks = load_tasks(spec["tasks"])
        if spec["exclude_oracle_reject"]:
            tasks = [task for task in tasks if task.oracle.kind != "reject"]
        task_ids = {task.task_id for task in tasks}
        records = [
            record
            for record in _records(spec["runs"])
            if record["task_id"] in task_ids
        ]
        arms: dict[str, Any] = {}
        for arm in ARM_ORDER:
            if "arms" in spec and arm not in spec["arms"]:
                continue
            selected = [record for record in records if record["arm"] == arm]
            if not selected:
                continue
            seen = Counter(record["task_id"] for record in selected)
            if set(seen) != task_ids or any(count != 1 for count in seen.values()):
                raise ValueError(
                    f"{tier_name}/{arm} does not contain each task exactly once"
                )
            successes = sum(
                bool(record["evaluation"]["semantic_success"])
                for record in selected
            )
            arms[arm] = {
                "success": successes,
                "total": len(selected),
                "success_rate": successes / len(selected),
                "outcomes": [
                    {
                        "task_id": record["task_id"],
                        "status": record["evaluation"]["status"],
                        "success": bool(
                            record["evaluation"]["semantic_success"]
                        ),
                    }
                    for record in sorted(selected, key=lambda item: item["task_id"])
                ],
            }
        tiers.append(
            {
                "tier": tier_name,
                "label": spec["label"],
                "task_count": len(tasks),
                "excluded_reject_tasks": (
                    len(load_tasks(spec["tasks"])) - len(tasks)
                ),
                "arms": arms,
            }
        )
    sourced_runs = [
        payload
        for path in sorted(SOURCED_ROOT.glob("seed-*/results.json"))
        if (payload := json.loads(path.read_text(encoding="utf-8")))
    ]
    sourced_records = [
        record for payload in sourced_runs for record in payload.get("runs", [])
    ]
    sourced_arms: dict[str, Any] = {}
    for arm in ["freeform", "rdkit_mcp", "molhands"]:
        selected = [
            record for record in sourced_records if record["arm"] == arm
        ]
        sourced_arms[arm] = {
            "success": sum(
                bool(record["evaluation"]["semantic_success"])
                for record in selected
            ),
            "total": len(selected),
        }
    return {
        "schema_version": "molhands-frontier-evidence.v1",
        "model": "gpt-6.2-sol",
        "seed": 0,
        "scope": (
            "Single-seed capability-frontier diagnostic on the frozen hard "
            "holdouts; not a replacement for the three-model, three-seed matrix."
        ),
        "tiers": tiers,
        "external_workflow_check": {
            "tasks": 3,
            "seeds": [0, 1, 2],
            "arms": sourced_arms,
        },
        "sources": {
            "root": _relative(RUN_ROOT),
            "external_workflow_root": _relative(SOURCED_ROOT),
            "semantic_rejection_scoring": (
                "Tasks whose oracle requires rejection are scored by whether "
                "the interface returned an explained rejection."
            ),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    payload = build_frontier_evidence()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(args.output)


if __name__ == "__main__":
    main()
