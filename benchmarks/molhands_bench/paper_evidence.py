"""Derive additional manuscript figures from frozen model runs.

This module adds evidence that is not available in aggregate result tables:
matched outcome transitions, deterministic valid-but-wrong failure taxonomy,
task-level multistep performance, application-domain coverage, and GPT
robustness to instruction and index perturbations.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from rdkit import Chem, RDLogger
from rdkit.Chem import rdMolDescriptors

from .models import Task
from .tasks import load_tasks

RDLogger.DisableLog("rdApp.*")

PUBLICATION_MODEL_ORDER = [
    "DeepSeek-V4.1-Flash",
    "Qwen3.8-Flash",
    "GLM-4-FlashX",
]
ROBUSTNESS_MODEL_ORDER = [
    "DeepSeek-V4.1-Flash",
    "Qwen3.8-Flash",
    "GLM-4-FlashX",
    "gpt-5.5",
    "gpt-5.6-luna",
]
FAILURE_ARM_ORDER = [
    "freeform",
    "checked",
    "rdkit_code",
    "rdkit_mcp",
    "molhands",
]
OUTCOME_ORDER = [
    "semantic success",
    "valid but wrong",
    "invalid or failed",
    "rejection error",
]
TAXONOMY_ORDER = [
    "unchanged parent",
    "partial multistep",
    "stereochemistry mismatch",
    "same formula, wrong site/topology",
    "same parent formula, changed graph",
    "wrong composition/topology",
]


def _canonical(smiles: str | None) -> str | None:
    if not smiles:
        return None
    molecule = Chem.MolFromSmiles(smiles)
    return Chem.MolToSmiles(molecule) if molecule is not None else None


def _canonical_without_stereo(smiles: str | None) -> str | None:
    if not smiles:
        return None
    molecule = Chem.MolFromSmiles(smiles)
    if molecule is None:
        return None
    Chem.RemoveStereochemistry(molecule)
    return Chem.MolToSmiles(molecule)


def _formula(smiles: str | None) -> str | None:
    if not smiles:
        return None
    molecule = Chem.MolFromSmiles(smiles)
    if molecule is None:
        return None
    return rdMolDescriptors.CalcMolFormula(molecule)


def _outcome(status: str) -> str:
    if status == "success":
        return "semantic success"
    if status == "valid_but_wrong":
        return "valid but wrong"
    if status in {"invalid", "failed"}:
        return "invalid or failed"
    return "rejection error"


def load_run_records(paths: Iterable[str | Path]) -> list[dict[str, Any]]:
    output: list[dict[str, Any]] = []
    for path_value in paths:
        payload = json.loads(Path(path_value).read_text(encoding="utf-8"))
        model = str(payload["manifest"]["model"])
        for run in payload.get("runs", []):
            output.append({**run, "model": model})
    return output


def _classify_valid_wrong(record: dict[str, Any], task: Task) -> str:
    structures = record["evaluation"].get("canonical_structures", [])
    if not structures:
        return "wrong composition/topology"
    submitted = _canonical(structures[0])
    if submitted is None:
        return "wrong composition/topology"
    parents = {
        value
        for smiles in task.parent_smiles
        if (value := _canonical(smiles)) is not None
    }
    targets = {
        value
        for smiles in task.oracle.expected_smiles
        if (value := _canonical(smiles)) is not None
    }
    if submitted in parents:
        return "unchanged parent"
    if task.family == "multistep":
        intermediates = {
            value
            for step in task.steps
            for smiles in step.expected_smiles
            if (value := _canonical(smiles)) is not None
        }
        if submitted in intermediates:
            return "partial multistep"

    submitted_flat = _canonical_without_stereo(submitted)
    target_flat_values = {
        value
        for target in targets
        if (value := _canonical_without_stereo(target)) is not None
    }
    if submitted_flat in target_flat_values and submitted not in targets:
        return "stereochemistry mismatch"

    submitted_formula = _formula(submitted)
    target_formulas = {
        value for target in targets if (value := _formula(target)) is not None
    }
    if submitted_formula in target_formulas:
        return "same formula, wrong site/topology"

    parent_formulas = {
        value
        for parent in task.parent_smiles
        if (value := _formula(parent)) is not None
    }
    if submitted_formula in parent_formulas:
        return "same parent formula, changed graph"
    return "wrong composition/topology"


def build_failure_evidence(
    records: list[dict[str, Any]],
    tasks: list[Task],
) -> dict[str, Any]:
    by_id = {task.task_id: task for task in tasks}
    paired: dict[tuple[str, str, int], dict[str, str]] = defaultdict(dict)
    for record in records:
        if record["arm"] not in {"freeform", "rdkit_mcp"}:
            continue
        paired[
            (record["model"], record["task_id"], int(record["seed"]))
        ][record["arm"]] = _outcome(record["evaluation"]["status"])

    transitions = Counter()
    by_model: dict[str, Counter[tuple[str, str]]] = defaultdict(Counter)
    for (model, _task_id, _seed), outcomes in paired.items():
        if set(outcomes) != {"freeform", "rdkit_mcp"}:
            continue
        key = (outcomes["freeform"], outcomes["rdkit_mcp"])
        transitions[key] += 1
        by_model[model][key] += 1

    taxonomy: Counter[tuple[str, str]] = Counter()
    for record in records:
        if (
            record["arm"] not in FAILURE_ARM_ORDER
            or record["evaluation"]["status"] != "valid_but_wrong"
        ):
            continue
        task = by_id.get(record["task_id"])
        if task is None:
            continue
        taxonomy[
            (
                record["arm"],
                _classify_valid_wrong(record, task),
            )
        ] += 1

    return {
        "schema_version": "molhands-failure-evidence.v1",
        "outcome_order": OUTCOME_ORDER,
        "transition_counts": [
            {
                "from": source,
                "to": target,
                "count": transitions[(source, target)],
            }
            for source in OUTCOME_ORDER
            for target in OUTCOME_ORDER
        ],
        "transition_by_model": {
            model: [
                {
                    "from": source,
                    "to": target,
                    "count": by_model[model][(source, target)],
                }
                for source in OUTCOME_ORDER
                for target in OUTCOME_ORDER
            ]
            for model in sorted(by_model)
        },
        "taxonomy_order": TAXONOMY_ORDER,
        "valid_wrong_taxonomy": {
            arm: {
                category: taxonomy[(arm, category)]
                for category in TAXONOMY_ORDER
            }
            for arm in FAILURE_ARM_ORDER
        },
    }


def build_multistep_evidence(
    records: list[dict[str, Any]],
    tasks: list[Task],
) -> dict[str, Any]:
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for record in records:
        if (
            record["arm"] == "molhands"
            and record["family"] == "multistep"
        ):
            grouped[(record["model"], record["task_id"])].append(record)

    rows = []
    for task in sorted(
        (task for task in tasks if task.family == "multistep"),
        key=lambda item: (len(item.steps), item.task_id),
    ):
        arm_results = {}
        for model in PUBLICATION_MODEL_ORDER:
            selected = grouped[(model, task.task_id)]
            success = sum(
                bool(record["evaluation"]["semantic_success"])
                for record in selected
            )
            failure_stages = Counter()
            for record in selected:
                if record["evaluation"]["semantic_success"]:
                    continue
                message = str(record.get("submission", {}).get("message") or "")
                if "did not complete step" in message:
                    failure_stages[message] += 1
                else:
                    failure_stages[record["evaluation"]["status"]] += 1
            arm_results[model] = {
                "success": success,
                "total": len(selected),
                "failure_stages": dict(failure_stages),
            }
        rows.append(
            {
                "task_id": task.task_id,
                "steps": len(task.steps),
                "family": task.family,
                "models": arm_results,
            }
        )
    return {
        "schema_version": "molhands-multistep-evidence.v1",
        "models": PUBLICATION_MODEL_ORDER,
        "tasks": rows,
    }


def build_domain_evidence(
    records: list[dict[str, Any]],
    tasks: list[Task],
) -> dict[str, Any]:
    by_id = {task.task_id: task for task in tasks}
    domains = sorted(
        {
            tag.split(":", 1)[1]
            for task in tasks
            for tag in task.tags
            if tag.startswith("domain:")
        }
    )
    cells: dict[tuple[str, str], dict[str, int]] = defaultdict(
        lambda: {"success": 0, "total": 0}
    )
    for record in records:
        if record["arm"] not in {"freeform", "rdkit_mcp", "molhands"}:
            continue
        task = by_id.get(record["task_id"])
        if task is None:
            continue
        task_domains = [
            tag.split(":", 1)[1]
            for tag in task.tags
            if tag.startswith("domain:")
        ]
        for domain in task_domains:
            cell = cells[(record["arm"], domain)]
            cell["total"] += 1
            cell["success"] += int(
                record["evaluation"]["semantic_success"]
            )
    return {
        "schema_version": "molhands-domain-evidence.v1",
        "domains": domains,
        "arms": ["freeform", "rdkit_mcp", "molhands"],
        "cells": {
            arm: {
                domain: cells[(arm, domain)] for domain in domains
            }
            for arm in ("freeform", "rdkit_mcp", "molhands")
        },
    }


def _source_task_id(record: dict[str, Any]) -> str | None:
    task = record.get("_task")
    if task is None:
        return None
    for tag in task.tags:
        if tag.startswith("robustness-source:"):
            return tag.split(":", 1)[1]
    return None


def build_robustness_evidence(
    base_records: list[dict[str, Any]],
    robustness_records: list[dict[str, Any]],
    base_tasks: list[Task],
    robustness_tasks: list[Task],
) -> dict[str, Any]:
    base_by_id = {task.task_id: task for task in base_tasks}
    robustness_by_id = {task.task_id: task for task in robustness_tasks}
    selected_source_ids = {
        _source_task_id({"_task": task})
        for task in robustness_tasks
    }

    for record in robustness_records:
        record["_task"] = robustness_by_id.get(record["task_id"])
    for record in base_records:
        record["_task"] = base_by_id.get(record["task_id"])

    def summarize(
        model: str,
        arm: str,
        condition: str,
    ) -> dict[str, int]:
        if condition == "original":
            selected = [
                record
                for record in base_records
                if record["model"] == model
                and record["arm"] == arm
                and record["task_id"] in {
                    source
                    for source in selected_source_ids
                    if source is not None
                }
            ]
        elif condition == "paraphrase":
            selected = [
                record
                for record in robustness_records
                if record["model"] == model
                and record["arm"] == arm
                and "robustness:paraphrase"
                in record["_task"].tags
            ]
        else:
            selected = [
                record
                for record in robustness_records
                if record["model"] == model
                and record["arm"] == arm
                and "robustness:index-permutation"
                in record["_task"].tags
            ]
        return {
            "success": sum(
                int(record["evaluation"]["semantic_success"])
                for record in selected
            ),
            "total": len(selected),
        }

    results = {}
    for model in ROBUSTNESS_MODEL_ORDER:
        results[model] = {}
        for arm in ("freeform", "rdkit_mcp", "molhands"):
            results[model][arm] = {
                condition: summarize(model, arm, condition)
                for condition in ("original", "paraphrase", "index")
            }

    return {
        "schema_version": "molhands-robustness-evidence.v1",
        "models": ROBUSTNESS_MODEL_ORDER,
        "arms": ["freeform", "rdkit_mcp", "molhands"],
        "conditions": ["original", "paraphrase", "index"],
        "results": results,
        "base_source_tasks": len(
            {source for source in selected_source_ids if source is not None}
        ),
        "paraphrase_tasks": sum(
            1
            for task in robustness_tasks
            if "robustness:paraphrase" in task.tags
        ),
        "index_tasks": sum(
            1
            for task in robustness_tasks
            if "robustness:index-permutation" in task.tags
        ),
    }


def build_paper_evidence(
    *,
    publication_runs: list[str | Path],
    robustness_runs: list[str | Path],
    base_runs: list[str | Path],
    tasks: list[Task],
    robustness_tasks: list[Task],
) -> dict[str, Any]:
    publication_records = load_run_records(publication_runs)
    robustness_records = load_run_records(robustness_runs)
    base_records = load_run_records(base_runs)
    return {
        "failure": build_failure_evidence(publication_records, tasks),
        "multistep": build_multistep_evidence(
            publication_records,
            tasks,
        ),
        "domains": build_domain_evidence(publication_records, tasks),
        "robustness": build_robustness_evidence(
            base_records,
            robustness_records,
            tasks,
            robustness_tasks,
        ),
    }


def render_evidence_report(payload: dict[str, Any]) -> str:
    lines = [
        "# Figure evidence and robustness report",
        "",
        (
            "This report is generated from locked model artifacts by "
            "`scripts/build_paper_evidence.py`."
        ),
        "",
        "## Valid-but-wrong anatomy",
        "",
        (
            "| Interface | Unchanged parent | Partial multistep | "
            "Stereo mismatch | Same formula, wrong site/topology | "
            "Changed graph, parent formula | Wrong composition/topology |"
        ),
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    taxonomy = payload["failure"]["valid_wrong_taxonomy"]
    order = payload["failure"]["taxonomy_order"]
    for arm in FAILURE_ARM_ORDER:
        lines.append(
            f"| `{arm}` | "
            + " | ".join(str(taxonomy[arm][category]) for category in order)
            + " |"
        )

    lines.extend(
        [
            "",
            "## Matched outcome transitions",
            "",
            (
                "| Free-form outcome | Semantic success | Valid but wrong | "
                "Invalid / failed | Rejection error |"
            ),
            "| --- | ---: | ---: | ---: | ---: |",
        ]
    )
    outcome_order = payload["failure"]["outcome_order"]
    transitions = {
        (row["from"], row["to"]): row["count"]
        for row in payload["failure"]["transition_counts"]
    }
    for source in outcome_order:
        lines.append(
            f"| {source} | "
            + " | ".join(
                str(transitions[(source, target)])
                for target in outcome_order
            )
            + " |"
        )

    lines.extend(
        [
            "",
            "## Multistep task matrix",
            "",
            "| Task | Steps | DeepSeek | Qwen | GLM |",
            "| --- | ---: | ---: | ---: | ---: |",
        ]
    )
    for row in payload["multistep"]["tasks"]:
        lines.append(
            f"| `{row['task_id']}` | {row['steps']} | "
            + " | ".join(
                f"{row['models'][model]['success']}/"
                f"{row['models'][model]['total']}"
                for model in payload["multistep"]["models"]
            )
            + " |"
        )

    lines.extend(
        [
            "",
            "## Robustness study",
            "",
            "| Model | Interface | Original | Paraphrase | Index aliases |",
            "| --- | --- | ---: | ---: | ---: |",
        ]
    )
    robustness = payload["robustness"]
    for model in robustness["models"]:
        for arm in robustness["arms"]:
            cells = robustness["results"][model][arm]
            lines.append(
                f"| `{model}` | `{arm}` | "
                + " | ".join(
                    f"{cells[condition]['success']}/"
                    f"{cells[condition]['total']}"
                    for condition in robustness["conditions"]
                )
                + " |"
            )

    lines.extend(
        [
            "",
            "## Frozen real-molecule domains",
            "",
            "| Interface | " + " | ".join(payload["domains"]["domains"]) + " |",
            "| --- | " + " | ".join("---:" for _ in payload["domains"]["domains"]) + " |",
        ]
    )
    for arm in payload["domains"]["arms"]:
        lines.append(
            f"| `{arm}` | "
            + " | ".join(
                f"{payload['domains']['cells'][arm][domain]['success']}/"
                f"{payload['domains']['cells'][arm][domain]['total']}"
                for domain in payload["domains"]["domains"]
            )
            + " |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publication-run", type=Path, action="append", required=True)
    parser.add_argument("--robustness-run", type=Path, action="append", required=True)
    parser.add_argument("--base-run", type=Path, action="append", required=True)
    parser.add_argument("--tasks", type=Path, required=True)
    parser.add_argument("--robustness-tasks", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--markdown-output", type=Path)
    args = parser.parse_args()

    payload = build_paper_evidence(
        publication_runs=args.publication_run,
        robustness_runs=args.robustness_run,
        base_runs=args.base_run,
        tasks=load_tasks(args.tasks),
        robustness_tasks=load_tasks(args.robustness_tasks),
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    if args.markdown_output is not None:
        args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
        args.markdown_output.write_text(
            render_evidence_report(payload),
            encoding="utf-8",
        )
    print(args.output)


if __name__ == "__main__":
    main()
