"""Summarize the frozen fused-ring generalization suite."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
RUN_ROOT = (
    ROOT
    / "benchmarks"
    / "results"
    / "model_suites"
    / "fusion_generalization_20261217"
)
TASK_PATH = (
    ROOT
    / "benchmarks"
    / "molhands_bench"
    / "data"
    / "test_fusion_generalization_tasks.jsonl"
)
OUTPUT = (
    ROOT
    / "reports"
    / "release_assets"
    / "fusion_generalization_evidence.json"
)
MARKDOWN = ROOT / "docs" / "FUSION_GENERALIZATION_EVIDENCE.md"
ARMS = ("freeform", "rdkit_code", "rdkit_mcp", "molhands")
MODELS = (
    "DeepSeek-V4.1-Flash",
    "Qwen3.8-Flash",
    "GLM-4-FlashX",
)


def _load_tasks() -> dict[str, dict[str, Any]]:
    tasks = [
        json.loads(line)
        for line in TASK_PATH.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    by_id = {task["task_id"]: task for task in tasks}
    if len(tasks) != 18 or len(by_id) != 18:
        raise ValueError("fusion-generalization task file must contain 18 tasks")
    return by_id


def _run_paths() -> list[Path]:
    return sorted(RUN_ROOT.glob("*/seed-*/results.json"))


def _cell(records: list[dict[str, Any]]) -> dict[str, Any]:
    total = len(records)
    success = sum(
        bool(record["evaluation"]["semantic_success"])
        for record in records
    )
    status = Counter(record["evaluation"]["status"] for record in records)
    return {
        "success": success,
        "total": total,
        "rate": success / total if total else 0.0,
        "status": dict(sorted(status.items())),
    }


def build() -> dict[str, Any]:
    tasks = _load_tasks()
    paths = _run_paths()
    if len(paths) != len(MODELS) * 3:
        raise ValueError(
            f"expected 9 model/seed result files, found {len(paths)}"
        )
    records: list[dict[str, Any]] = []
    observed_seeds: dict[str, set[int]] = {model: set() for model in MODELS}
    for path in paths:
        payload = json.loads(path.read_text(encoding="utf-8"))
        model = str(payload["manifest"]["model"])
        seed = int(payload["manifest"]["seed"])
        if model not in observed_seeds:
            raise ValueError(f"unexpected model in suite: {model}")
        if tuple(payload["manifest"]["arms"]) != ARMS:
            raise ValueError(f"unexpected arms in {path}")
        expected = {
            (task_id, arm)
            for task_id in tasks
            for arm in ARMS
        }
        observed = {
            (record["task_id"], record["arm"])
            for record in payload["runs"]
        }
        if observed != expected or len(payload["runs"]) != 72:
            raise ValueError(f"incomplete model/seed results: {path}")
        observed_seeds[model].add(seed)
        for record in payload["runs"]:
            records.append(
                {
                    **record,
                    "suite_seed": seed,
                    "suite_model": model,
                    "edge_kind": next(
                        tag.split(":", 1)[1]
                        for tag in tasks[record["task_id"]]["tags"]
                        if tag.startswith("fusion-edge:")
                    ),
                }
            )
    for model, seeds in observed_seeds.items():
        if seeds != {0, 1, 2}:
            raise ValueError(f"incomplete seeds for {model}: {seeds}")
    by_model: dict[str, dict[str, dict[str, Any]]] = {}
    pooled: dict[str, dict[str, Any]] = {}
    by_edge_kind: dict[str, dict[str, dict[str, Any]]] = {}
    for arm in ARMS:
        arm_records = [record for record in records if record["arm"] == arm]
        pooled[arm] = _cell(arm_records)
        by_model[arm] = {}
        by_edge_kind[arm] = {}
        for model in MODELS:
            model_records = [
                record
                for record in arm_records
                if record["suite_model"] == model
            ]
            by_model[arm][model] = _cell(model_records)
        for edge_kind in ("c-c", "c-n", "n-n"):
            edge_records = [
                record
                for record in arm_records
                if record["edge_kind"] == edge_kind
            ]
            by_edge_kind[arm][edge_kind] = _cell(edge_records)
    return {
        "schema_version": "molhands-fusion-generalization-evidence.v1",
        "task_file": str(TASK_PATH.relative_to(ROOT)),
        "task_set_sha256": json.loads(
            TASK_PATH.with_suffix(".lock.json").read_text(encoding="utf-8")
        )["sha256"],
        "run_root": str(RUN_ROOT.relative_to(ROOT)),
        "models": list(MODELS),
        "arms": list(ARMS),
        "seeds": [0, 1, 2],
        "evaluation_count": len(records),
        "by_arm": by_model,
        "pooled": pooled,
        "by_edge_kind": by_edge_kind,
    }


def render_markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# Fused-ring generalization evidence",
        "",
        (
            f"The frozen suite contains 18 tasks over 12 parent structures and "
            f"{payload['evaluation_count']} model-interface evaluations."
        ),
        "",
        "| Interface | Model | Exact | Rate |",
        "| --- | --- | ---: | ---: |",
    ]
    for arm in payload["arms"]:
        for model in payload["models"]:
            cell = payload["by_arm"][arm][model]
            lines.append(
                f"| `{arm}` | {model} | {cell['success']}/{cell['total']} | "
                f"{100 * cell['rate']:.1f}% |"
            )
        cell = payload["pooled"][arm]
        lines.append(
            f"| `{arm}` | **Pooled** | {cell['success']}/{cell['total']} | "
            f"**{100 * cell['rate']:.1f}%** |"
        )
    lines.extend(
        [
            "",
            "## By fusion-edge type",
            "",
            "| Interface | C-C | C-N | N-N |",
            "| --- | ---: | ---: | ---: |",
        ]
    )
    for arm in payload["arms"]:
        cells = payload["by_edge_kind"][arm]
        lines.append(
            f"| `{arm}` | "
            + " | ".join(
                f"{cells[kind]['success']}/{cells[kind]['total']} "
                f"({100 * cells[kind]['rate']:.1f}%)"
                for kind in ("c-c", "c-n", "n-n")
            )
            + " |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    payload = build()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True)
        + "\n",
        encoding="utf-8",
    )
    MARKDOWN.parent.mkdir(parents=True, exist_ok=True)
    MARKDOWN.write_text(render_markdown(payload), encoding="utf-8")
    print(OUTPUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
