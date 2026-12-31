"""Publication statistics for saved model trials.

The analysis uses tasks, not seeds, as the unit of inference. Confidence
intervals are produced with a deterministic bootstrap over parent-structure
clusters so that tasks derived from the same molecule are not treated as
independent evidence.
"""

from __future__ import annotations

import argparse
import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean
from typing import Any

from rdkit import Chem, RDLogger

from .tasks import load_tasks

RDLogger.DisableLog("rdApp.error")

ARM_ORDER = [
    "freeform",
    "checked",
    "rdkit_code",
    "rdkit_mcp",
    "typed_tools",
    "molhands_no_lineage",
    "molhands_unguarded",
    "molhands",
]

COMPLEXITY_BINS = [
    ("<=6", 0, 6),
    ("7--14", 7, 14),
    ("15--54", 15, 54),
    (">=55", 55, None),
]
LOCAL_EDIT_COMPLEXITY_BINS = [
    ("3--10", 3, 10),
    ("11--30", 11, 30),
    ("31--80", 31, 80),
    ("81--140", 81, 140),
]
LOCAL_EDIT_FAMILIES = {
    "atom_edit",
    "bond_edit",
    "substructure_replace",
}


def _canonical(smiles: str | None) -> str | None:
    if not smiles:
        return None
    molecule = Chem.MolFromSmiles(smiles)
    return Chem.MolToSmiles(molecule) if molecule is not None else None


def _parent_heavy_atoms(task: Any) -> int | None:
    counts = []
    for smiles in task.parent_smiles:
        molecule = Chem.MolFromSmiles(smiles)
        if molecule is not None:
            counts.append(molecule.GetNumHeavyAtoms())
    return max(counts) if counts else None


def _task_clusters(tasks: list[Any]) -> dict[str, str]:
    output: dict[str, str] = {}
    for task in tasks:
        parents = tuple(
            sorted(
                value
                for smiles in task.parent_smiles
                if (value := _canonical(smiles)) is not None
            )
        )
        output[task.task_id] = "|".join(parents) or task.task_id
    return output


def _claim_status(run: dict[str, Any], parents: set[str]) -> str:
    submission = run.get("submission", {})
    if (
        submission.get("outcome") != "structure"
        or not str(submission.get("claimed_change") or "").strip()
    ):
        return "not_applicable"
    submitted = {
        value
        for smiles in submission.get("structures", [])
        if (value := _canonical(smiles)) is not None
    }
    if not submitted:
        return "claimed_invalid"
    if submitted <= parents:
        return "claimed_parent_unchanged"
    return "claimed_changed"


def _bootstrap_mean(
    values: list[float],
    *,
    iterations: int,
    rng: random.Random,
) -> tuple[float, float]:
    if not values:
        return 0.0, 0.0
    samples = []
    for _ in range(iterations):
        samples.append(
            fmean(values[rng.randrange(len(values))] for _ in values)
        )
    samples.sort()
    low = samples[int(0.025 * (len(samples) - 1))]
    high = samples[int(0.975 * (len(samples) - 1))]
    return low, high


def _cluster_values(
    records: list[dict[str, Any]],
    *,
    clusters: dict[str, str],
    arm: str,
) -> dict[str, list[float]]:
    grouped: dict[str, list[float]] = defaultdict(list)
    for record in records:
        if record.get("arm") != arm:
            continue
        grouped[clusters[record["task_id"]]].append(
            float(record["evaluation"]["semantic_success"])
        )
    return {
        cluster: [fmean(values)] * len(values)
        for cluster, values in grouped.items()
    }


def _bootstrap_cluster_rate(
    grouped: dict[str, list[float]],
    *,
    iterations: int,
    rng: random.Random,
) -> tuple[float, float]:
    keys = sorted(grouped)
    if not keys:
        return 0.0, 0.0
    samples = []
    for _ in range(iterations):
        selected = [keys[rng.randrange(len(keys))] for _ in keys]
        values = [value for key in selected for value in grouped[key]]
        samples.append(fmean(values))
    samples.sort()
    return (
        samples[int(0.025 * (len(samples) - 1))],
        samples[int(0.975 * (len(samples) - 1))],
    )


def analyze_runs(
    run_payloads: list[dict[str, Any]],
    *,
    tasks: list[Any],
    bootstrap_iterations: int = 4000,
    bootstrap_seed: int = 20261204,
) -> dict[str, Any]:
    by_id = {task.task_id: task for task in tasks}
    clusters = _task_clusters(tasks)
    records: list[dict[str, Any]] = []
    task_hashes = set()
    for payload in run_payloads:
        manifest = payload.get("manifest", {})
        if manifest.get("task_set_sha256"):
            task_hashes.add(str(manifest["task_set_sha256"]))
        for run in payload.get("runs", []):
            if run.get("task_id") not in by_id:
                continue
            parent_set = {
                value
                for smiles in by_id[run["task_id"]].parent_smiles
                if (value := _canonical(smiles)) is not None
            }
            records.append(
                {
                    **run,
                    "claim_status": _claim_status(run, parent_set),
                }
            )

    models = sorted({record["model"] for record in records})
    arms = [
        arm
        for arm in ARM_ORDER
        if any(record["arm"] == arm for record in records)
    ]
    rng = random.Random(bootstrap_seed)
    aggregates: dict[str, dict[str, Any]] = {}
    for model in models:
        model_records = [
            record for record in records if record["model"] == model
        ]
        aggregates[model] = {}
        for arm in arms:
            selected = [
                record for record in model_records if record["arm"] == arm
            ]
            if not selected:
                continue
            status = Counter(record["claim_status"] for record in selected)
            successes = sum(
                bool(record["evaluation"]["semantic_success"])
                for record in selected
            )
            input_tokens = sum(
                int(record.get("metadata", {}).get("input_tokens", 0))
                for record in selected
            )
            output_tokens = sum(
                int(record.get("metadata", {}).get("output_tokens", 0))
                for record in selected
            )
            costs = [
                float(value)
                for record in selected
                if (value := record.get("metadata", {}).get("estimated_cost"))
                is not None
            ]
            calls = sum(
                int(record.get("metadata", {}).get("call_count", 0))
                for record in selected
            )
            grouped = _cluster_values(
                model_records,
                clusters=clusters,
                arm=arm,
            )
            ci_low, ci_high = _bootstrap_cluster_rate(
                grouped,
                iterations=bootstrap_iterations,
                rng=rng,
            )
            claimed = sum(
                value
                for key, value in status.items()
                if key.startswith("claimed_")
            )
            aggregates[model][arm] = {
                "evaluations": len(selected),
                "success": successes,
                "success_rate": successes / len(selected),
                "success_ci95": [ci_low, ci_high],
                "parent_clusters": len(grouped),
                "claim_status": dict(status),
                "claimed_edit_runs": claimed,
                "claimed_parent_unchanged_rate": (
                    status.get("claimed_parent_unchanged", 0) / claimed
                    if claimed
                    else None
                ),
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_tokens": input_tokens + output_tokens,
                "call_count": calls,
                "estimated_cost_cny": sum(costs) if costs else None,
            }

    paired: dict[str, dict[str, Any]] = {}
    for model in models:
        if "molhands" not in aggregates[model]:
            continue
        model_records = [
            record for record in records if record["model"] == model
        ]
        keyed: dict[tuple[str, int, str], bool] = {}
        for record in model_records:
            keyed[
                (
                    record["task_id"],
                    int(record["seed"]),
                    record["arm"],
                )
            ] = bool(record["evaluation"]["semantic_success"])
        paired[model] = {}
        for arm in arms:
            if arm == "molhands":
                continue
            differences: dict[str, list[float]] = defaultdict(list)
            discordant_full_only = 0
            discordant_arm_only = 0
            joined = 0
            for task_id, task_cluster in clusters.items():
                for seed in sorted(
                    {
                        int(record["seed"])
                        for record in model_records
                        if record["task_id"] == task_id
                    }
                ):
                    full_key = (task_id, seed, "molhands")
                    arm_key = (task_id, seed, arm)
                    if full_key not in keyed or arm_key not in keyed:
                        continue
                    full_success = keyed[full_key]
                    arm_success = keyed[arm_key]
                    differences[task_cluster].append(
                        float(full_success) - float(arm_success)
                    )
                    discordant_full_only += int(full_success and not arm_success)
                    discordant_arm_only += int(arm_success and not full_success)
                    joined += 1
            if not joined:
                continue
            expanded = {
                cluster: [fmean(values)] * len(values)
                for cluster, values in differences.items()
            }
            low, high = _bootstrap_cluster_rate(
                expanded,
                iterations=bootstrap_iterations,
                rng=rng,
            )
            paired[model][arm] = {
                "joined_evaluations": joined,
                "mean_difference": fmean(
                    value for values in differences.values() for value in values
                ),
                "difference_ci95": [low, high],
                "full_only": discordant_full_only,
                "comparison_only": discordant_arm_only,
            }

    observed_task_ids = {record["task_id"] for record in records}
    task_metadata = {}
    for task in tasks:
        if task.task_id not in observed_task_ids:
            continue
        heavy_atoms = _parent_heavy_atoms(task)
        if heavy_atoms is None:
            continue
        task_metadata[task.task_id] = {
            "family": task.family,
            "parent_heavy_atoms": heavy_atoms,
        }

    def summarize_complexity(
        *,
        label: str,
        minimum_heavy_atoms: int | None,
        maximum_heavy_atoms: int | None,
        families: set[str] | None = None,
    ) -> dict[str, Any]:
        selected_ids = {
            task_id
            for task_id, metadata in task_metadata.items()
            if (
                (families is None or metadata["family"] in families)
                and
                (
                    minimum_heavy_atoms is None
                    or metadata["parent_heavy_atoms"] >= minimum_heavy_atoms
                )
                and (
                    maximum_heavy_atoms is None
                    or metadata["parent_heavy_atoms"] <= maximum_heavy_atoms
                )
            )
        }
        family_counts = Counter(
            task_metadata[task_id]["family"] for task_id in selected_ids
        )
        parent_heavy_atom_values = [
            task_metadata[task_id]["parent_heavy_atoms"]
            for task_id in selected_ids
        ]
        arm_cells = {}
        for arm in arms:
            selected = [
                record
                for record in records
                if record["task_id"] in selected_ids and record["arm"] == arm
            ]
            successes = sum(
                bool(record["evaluation"]["semantic_success"])
                for record in selected
            )
            arm_cells[arm] = {
                "success": successes,
                "evaluations": len(selected),
                "success_rate": successes / len(selected) if selected else None,
            }

        molhands_rate = arm_cells.get("molhands", {}).get("success_rate")
        advantages = {}
        if molhands_rate is not None:
            for arm, cell in arm_cells.items():
                arm_rate = cell["success_rate"]
                if arm == "molhands" or arm_rate is None:
                    continue
                advantages[arm] = molhands_rate - arm_rate

        return {
            "label": label,
            "minimum_heavy_atoms": minimum_heavy_atoms,
            "maximum_heavy_atoms": maximum_heavy_atoms,
            "task_count": len(selected_ids),
            "parent_heavy_atom_mean": (
                fmean(parent_heavy_atom_values)
                if parent_heavy_atom_values
                else None
            ),
            "family_counts": dict(sorted(family_counts.items())),
            "arms": arm_cells,
            "molhands_minus_arm": advantages,
        }

    complexity_bins = [
        summarize_complexity(
            label=label,
            minimum_heavy_atoms=minimum,
            maximum_heavy_atoms=maximum,
        )
        for label, minimum, maximum in COMPLEXITY_BINS
    ]
    complexity_overall = summarize_complexity(
        label="all",
        minimum_heavy_atoms=None,
        maximum_heavy_atoms=None,
    )
    local_edit_bins = [
        summarize_complexity(
            label=label,
            minimum_heavy_atoms=minimum,
            maximum_heavy_atoms=maximum,
            families=LOCAL_EDIT_FAMILIES,
        )
        for label, minimum, maximum in LOCAL_EDIT_COMPLEXITY_BINS
    ]
    local_edit_overall = summarize_complexity(
        label="all",
        minimum_heavy_atoms=None,
        maximum_heavy_atoms=None,
        families=LOCAL_EDIT_FAMILIES,
    )
    local_edit_task_results = {}
    for task_id, metadata in sorted(task_metadata.items()):
        if metadata["family"] not in LOCAL_EDIT_FAMILIES:
            continue
        arm_results = {}
        for arm in arms:
            selected = [
                record
                for record in records
                if record["task_id"] == task_id and record["arm"] == arm
            ]
            successes = sum(
                bool(record["evaluation"]["semantic_success"])
                for record in selected
            )
            arm_results[arm] = {
                "success": successes,
                "evaluations": len(selected),
                "success_rate": successes / len(selected) if selected else None,
            }
        local_edit_task_results[task_id] = {
            **metadata,
            "arms": arm_results,
        }

    return {
        "schema_version": "molhands-publication-analysis.v1",
        "bootstrap_iterations": bootstrap_iterations,
        "bootstrap_seed": bootstrap_seed,
        "unit_of_inference": "parent-structure cluster",
        "task_count": len(tasks),
        "task_set_sha256": sorted(task_hashes),
        "models": models,
        "arms": arms,
        "aggregates": aggregates,
        "paired_differences": paired,
        "complexity_analysis": {
            "metric": "maximum parent heavy-atom count",
            "unit": "evaluation",
            "tasks": dict(sorted(task_metadata.items())),
            "bins": complexity_bins,
            "overall": complexity_overall,
            "local_edit_control": {
                "families": sorted(LOCAL_EDIT_FAMILIES),
                "bins": local_edit_bins,
                "overall": local_edit_overall,
                "tasks": local_edit_task_results,
            },
            "caveat": (
                "Post hoc stratification. Atom count is correlated with task "
                "family in this frozen matrix and does not identify a causal "
                "effect of molecular size."
            ),
        },
    }


def render_report(payload: dict[str, Any]) -> str:
    lines = [
        "# MolHands publication analysis",
        "",
        f"Tasks: {payload['task_count']}.",
        "",
        (
            "Confidence intervals use deterministic bootstrap over "
            f"{payload['unit_of_inference']} units "
            f"(n={payload['bootstrap_iterations']}). Repeated seeds remain "
            "inside their task cluster and are not treated as independent "
            "replications."
        ),
        "",
        "## Semantic success",
        "",
        "| model | arm | success | rate | cluster-bootstrap 95% CI |",
        "| --- | --- | ---: | ---: | ---: |",
    ]
    for model in payload["models"]:
        for arm in payload["arms"]:
            cell = payload["aggregates"][model].get(arm)
            if not cell:
                continue
            low, high = cell["success_ci95"]
            lines.append(
                f"| `{model}` | `{arm}` | {cell['success']}/"
                f"{cell['evaluations']} | {cell['success_rate']:.1%} | "
                f"{low:.1%}--{high:.1%} |"
            )

    complexity = payload.get("complexity_analysis")
    if complexity:
        lines.extend(
            [
                "",
                "## Molecular complexity",
                "",
                (
                    "Tasks are stratified by the maximum heavy-atom count "
                    "across their frozen parent structures. This is a post hoc "
                    "descriptive analysis: atom count is correlated with task "
                    "family and is not treated as a causal intervention."
                ),
                "",
                (
                    "| parent heavy atoms | tasks | free-form | RDKit code | "
                    "generic RDKit MCP | MolHands | MolHands - MCP |"
                ),
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
            ]
        )
        for cell in [*complexity["bins"], complexity["overall"]]:
            arm_cells = cell["arms"]
            mcp_gap = cell["molhands_minus_arm"].get("rdkit_mcp")

            def rate(arm: str, cells=arm_cells) -> str:
                selected = cells.get(arm, {})
                success = selected.get("success", 0)
                evaluations = selected.get("evaluations", 0)
                return (
                    f"{success}/{evaluations} "
                    f"({success / evaluations:.1%})"
                    if evaluations
                    else "N/A"
                )

            lines.append(
                f"| {cell['label']} | {cell['task_count']} | "
                f"{rate('freeform')} | {rate('rdkit_code')} | "
                f"{rate('rdkit_mcp')} | {rate('molhands')} | "
                f"{'N/A' if mcp_gap is None else f'{mcp_gap * 100:+.1f} pp'} |"
            )

        local_control = complexity.get("local_edit_control")
        if local_control:
            lines.extend(
                [
                    "",
                    "### Size-controlled local-edit view",
                    "",
                    (
                        "The following view fixes the operation families to "
                        "atom edits, bond edits, substructure replacement, and "
                        "safe rejection, allowing parent size to be compared "
                        "without the matrix's larger fused-ring and multi-step "
                        "clusters."
                    ),
                    "",
                    (
                        "| parent heavy atoms | tasks | free-form | RDKit code | "
                        "generic RDKit MCP | MolHands | MolHands - free-form |"
                    ),
                    "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
                ]
            )
            for cell in local_control["bins"]:
                arm_cells = cell["arms"]
                freeform_gap = cell["molhands_minus_arm"].get("freeform")

                def rate(arm: str, cells=arm_cells) -> str:
                    selected = cells.get(arm, {})
                    success = selected.get("success", 0)
                    evaluations = selected.get("evaluations", 0)
                    return (
                        f"{success}/{evaluations} "
                        f"({success / evaluations:.1%})"
                        if evaluations
                        else "N/A"
                    )

                lines.append(
                    f"| {cell['label']} | {cell['task_count']} | "
                    f"{rate('freeform')} | {rate('rdkit_code')} | "
                    f"{rate('rdkit_mcp')} | {rate('molhands')} | "
                    f"{'N/A' if freeform_gap is None else f'{freeform_gap * 100:+.1f} pp'} |"
                )

    lines.extend(
        [
            "",
            "## Claim-structure consistency",
            "",
            (
                "A claimed-edit run is a structured submission that explicitly "
                "states a change. `parent unchanged` means the submitted "
                "canonical structure is still the parent despite that claim."
            ),
            "",
            (
                "| model | arm | explicit claims | claimed, parent unchanged | "
                "rate among claims |"
            ),
            "| --- | --- | ---: | ---: | ---: |",
        ]
    )
    for model in payload["models"]:
        for arm in payload["arms"]:
            cell = payload["aggregates"][model].get(arm)
            if not cell or not cell["claimed_edit_runs"]:
                continue
            unchanged = cell["claim_status"].get(
                "claimed_parent_unchanged", 0
            )
            lines.append(
                f"| `{model}` | `{arm}` | {cell['claimed_edit_runs']} | "
                f"{unchanged} | {cell['claimed_parent_unchanged_rate']:.1%} |"
            )

    lines.extend(
        [
            "",
            "## Paired contract ablations",
            "",
            (
                "Positive values favor full MolHands. Clusters are resampled "
                "with replacement; the confidence interval describes variation "
                "across parent structures in this frozen set."
            ),
            "",
            (
                "| model | comparison | joined evaluations | difference | "
                "95% CI | full only | comparison only |"
            ),
            "| --- | --- | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for model in payload["models"]:
        for arm, cell in payload["paired_differences"].get(model, {}).items():
            low, high = cell["difference_ci95"]
            lines.append(
                f"| `{model}` | `{arm}` | {cell['joined_evaluations']} | "
                f"{cell['mean_difference']:+.1%} | "
                f"{low:+.1%}--{high:+.1%} | "
                f"{cell['full_only']} | {cell['comparison_only']} |"
            )

    lines.extend(
        [
            "",
            "## Resource use",
            "",
            "| model | arm | calls | total tokens | cost (CNY) |",
            "| --- | --- | ---: | ---: | ---: |",
        ]
    )
    for model in payload["models"]:
        for arm in payload["arms"]:
            cell = payload["aggregates"][model].get(arm)
            if not cell:
                continue
            cost = cell["estimated_cost_cny"]
            lines.append(
                f"| `{model}` | `{arm}` | {cell['call_count']} | "
                f"{cell['total_tokens']:,} | "
                f"{'N/A' if cost is None else f'¥{cost:.3f}'} |"
            )
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, action="append", required=True)
    parser.add_argument("--tasks", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--json-output", type=Path)
    parser.add_argument("--bootstrap-iterations", type=int, default=4000)
    args = parser.parse_args()

    run_payloads = [
        json.loads(path.read_text(encoding="utf-8"))
        for path in args.run
    ]
    payload = analyze_runs(
        run_payloads,
        tasks=load_tasks(args.tasks),
        bootstrap_iterations=args.bootstrap_iterations,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render_report(payload), encoding="utf-8")
    if args.json_output is not None:
        args.json_output.parent.mkdir(parents=True, exist_ok=True)
        args.json_output.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True)
            + "\n",
            encoding="utf-8",
        )
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
