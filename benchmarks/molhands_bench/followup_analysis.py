"""Analyze the frozen follow-up suites and audit recorded MolHands runs.

This module performs three analyses used in the paper revision:

1. size-balanced exact-edit performance across four heavy-atom bins;
2. exact final-state performance and intermediate-state progress across
   2-, 4-, 6-, and 8-step construction trajectories;
3. offline replay and state-continuity checks for recorded MolHands actions.

All calculations use saved task and model artifacts.  No model API is called.
"""

from __future__ import annotations

import argparse
import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean
from typing import Any

from rdkit import RDLogger

from molhands.chemistry import parse_molecule, validate_smiles

from .adapters import _execute_action, build_task_context
from .models import Task, ToolTrace
from .tasks import load_tasks

RDLogger.DisableLog("rdApp.error")

SIZE_BIN_ORDER = ("3--10", "11--30", "31--80", "81--140")
SIZE_ARM_ORDER = ("freeform", "rdkit_code", "rdkit_mcp", "molhands")
TRAJECTORY_LENGTH_ORDER = (2, 4, 6, 8)
TRAJECTORY_ARM_ORDER = ("rdkit_code", "molhands")


def _canonical(smiles: str | None) -> str | None:
    if not smiles:
        return None
    report = validate_smiles(smiles)
    return report.canonical_smiles if report.valid else None


def _canonical_set(values: list[str]) -> set[str]:
    return {
        canonical
        for value in values
        if (canonical := _canonical(value)) is not None
    }


def _task_cluster(task: Task) -> str:
    parents = sorted(
        value
        for smiles in task.parent_smiles
        if (value := _canonical(smiles)) is not None
    )
    return "|".join(parents) or task.task_id


def _heavy_atoms(task: Task) -> int:
    return max(
        parse_molecule(smiles).GetNumHeavyAtoms()
        for smiles in task.parent_smiles
    )


def _size_bin(task: Task) -> str:
    for tag in task.tags:
        if tag.startswith("size-bin:"):
            return tag.split(":", 1)[1]
    raise ValueError(f"{task.task_id} has no size-bin tag")


def _load_run_payloads(paths: list[Path]) -> list[dict[str, Any]]:
    return [
        json.loads(path.read_text(encoding="utf-8"))
        for path in sorted(paths)
    ]


def _records(
    payloads: list[dict[str, Any]],
    tasks: list[Task],
    allowed_arms: set[str],
) -> list[dict[str, Any]]:
    task_ids = {task.task_id for task in tasks}
    records = []
    for payload in payloads:
        for record in payload.get("runs", []):
            if (
                record.get("task_id") in task_ids
                and record.get("arm") in allowed_arms
            ):
                records.append(record)
    return records


def _cluster_bootstrap_ci(
    values_by_cluster: dict[str, list[float]],
    *,
    iterations: int,
    rng: random.Random,
) -> list[float]:
    keys = sorted(values_by_cluster)
    if not keys:
        return [0.0, 0.0]
    samples = []
    for _ in range(iterations):
        selected = [keys[rng.randrange(len(keys))] for _ in keys]
        values = [
            value
            for key in selected
            for value in values_by_cluster[key]
        ]
        samples.append(fmean(values))
    samples.sort()
    return [
        samples[int(0.025 * (len(samples) - 1))],
        samples[int(0.975 * (len(samples) - 1))],
    ]


def _rate_summary(
    records: list[dict[str, Any]],
    *,
    tasks_by_id: dict[str, Task],
    iterations: int,
    seed: int,
) -> dict[str, Any]:
    if not records:
        return {"evaluations": 0, "success": 0, "rate": None, "ci95": None}
    grouped: dict[str, list[float]] = defaultdict(list)
    for record in records:
        task = tasks_by_id[record["task_id"]]
        grouped[_task_cluster(task)].append(
            float(record["evaluation"]["semantic_success"])
        )
    successes = sum(
        bool(record["evaluation"]["semantic_success"]) for record in records
    )
    return {
        "evaluations": len(records),
        "success": successes,
        "rate": successes / len(records),
        "ci95": _cluster_bootstrap_ci(
            grouped, iterations=iterations, rng=random.Random(seed)
        ),
        "status": dict(
            Counter(record["evaluation"]["status"] for record in records)
        ),
    }


def _paired_summary(
    records: list[dict[str, Any]],
    *,
    tasks_by_id: dict[str, Task],
    full_arm: str,
    comparison_arm: str,
    iterations: int,
    seed: int,
) -> dict[str, Any] | None:
    keyed: dict[tuple[str, str, int, str], bool] = {}
    for record in records:
        keyed[
            (
                record["model"],
                record["task_id"],
                int(record["seed"]),
                record["arm"],
            )
        ] = bool(record["evaluation"]["semantic_success"])
    differences: dict[str, list[float]] = defaultdict(list)
    joined = 0
    for model, task_id, trial_seed, arm in list(keyed):
        if arm != full_arm:
            continue
        other_key = (model, task_id, trial_seed, comparison_arm)
        if other_key not in keyed:
            continue
        joined += 1
        cluster = _task_cluster(tasks_by_id[task_id])
        differences[cluster].append(
            float(keyed[(model, task_id, trial_seed, arm)])
            - float(keyed[other_key])
        )
    if not differences:
        return None
    low, high = _cluster_bootstrap_ci(
        differences, iterations=iterations, rng=random.Random(seed)
    )
    values = [value for cell in differences.values() for value in cell]
    return {
        "joined_evaluations": joined,
        "mean_difference": fmean(values),
        "difference_ci95": [low, high],
    }


def analyze_size_suite(
    *,
    payloads: list[dict[str, Any]],
    tasks: list[Task],
    bootstrap_iterations: int = 4000,
) -> dict[str, Any]:
    tasks_by_id = {task.task_id: task for task in tasks}
    records = _records(payloads, tasks, set(SIZE_ARM_ORDER))
    models = sorted({record["model"] for record in records})

    def summarize(selection: Any) -> dict[str, Any]:
        output: dict[str, Any] = {}
        for arm in SIZE_ARM_ORDER:
            selected = [
                record
                for record in records
                if record["arm"] == arm and selection(record)
            ]
            output[arm] = _rate_summary(
                selected,
                tasks_by_id=tasks_by_id,
                iterations=bootstrap_iterations,
                seed=20261217,
            )
        return output

    by_bin = {}
    for index, bin_label in enumerate(SIZE_BIN_ORDER):
        by_bin[bin_label] = summarize(
            lambda record, label=bin_label: (
                _size_bin(tasks_by_id[record["task_id"]]) == label
            )
        )
        for arm in SIZE_ARM_ORDER:
            selected = [
                record
                for record in records
                if record["arm"] == arm
                and _size_bin(tasks_by_id[record["task_id"]]) == bin_label
            ]
            # Re-seed so each cell has a stable bootstrap stream.
            by_bin[bin_label][arm] = _rate_summary(
                selected,
                tasks_by_id=tasks_by_id,
                iterations=bootstrap_iterations,
                seed=20261217 + index * 10 + SIZE_ARM_ORDER.index(arm),
            )

    by_family = {}
    for index, family in enumerate(
        ("atom_edit", "bond_edit", "substructure_replace")
    ):
        by_family[family] = {}
        for arm in SIZE_ARM_ORDER:
            selected = [
                record
                for record in records
                if record["arm"] == arm
                and tasks_by_id[record["task_id"]].family == family
            ]
            by_family[family][arm] = _rate_summary(
                selected,
                tasks_by_id=tasks_by_id,
                iterations=bootstrap_iterations,
                seed=20261217 + 100 + index * 10 + SIZE_ARM_ORDER.index(arm),
            )

    by_model = {}
    for model_index, model in enumerate(models):
        by_model[model] = {}
        for arm in SIZE_ARM_ORDER:
            selected = [
                record
                for record in records
                if record["model"] == model and record["arm"] == arm
            ]
            by_model[model][arm] = _rate_summary(
                selected,
                tasks_by_id=tasks_by_id,
                iterations=bootstrap_iterations,
                seed=20261217
                + 200
                + model_index * 10
                + SIZE_ARM_ORDER.index(arm),
            )

    paired = {}
    for arm_index, arm in enumerate(
        arm for arm in SIZE_ARM_ORDER if arm != "molhands"
    ):
        paired[arm] = _paired_summary(
            records,
            tasks_by_id=tasks_by_id,
            full_arm="molhands",
            comparison_arm=arm,
            iterations=bootstrap_iterations,
            seed=20261217 + 400 + arm_index,
        )

    return {
        "schema_version": "molhands-size-followup-analysis.v1",
        "task_count": len(tasks),
        "models": models,
        "arms": list(SIZE_ARM_ORDER),
        "overall": summarize(lambda _record: True),
        "by_bin": by_bin,
        "by_family": by_family,
        "by_model": by_model,
        "paired_molhands_difference": paired,
    }


def _final_reached_step(
    record: dict[str, Any],
    task: Task,
) -> int:
    structures = _canonical_set(
        record.get("evaluation", {}).get("canonical_structures", [])
    )
    reached = 0
    for index, step in enumerate(task.steps, start=1):
        if structures & _canonical_set(step.expected_smiles):
            reached = index
    return reached


def _molhands_reached_step(
    record: dict[str, Any],
    task: Task,
) -> int:
    reached = 0
    traces = record.get("tool_traces", [])
    for index, step in enumerate(task.steps, start=1):
        expected = _canonical_set(step.expected_smiles)
        matches = any(
            trace.get("status") == "candidate"
            and _canonical_set(trace.get("structures", [])) & expected
            for trace in traces
            if int(trace.get("step", 0)) == index
        )
        if not matches:
            break
        reached = index
    return reached


def _state_link_errors(record: dict[str, Any]) -> int:
    """Count later steps that do not consume an ID produced in the prior step."""

    traces = record.get("tool_traces", [])
    errors = 0
    latest_ids_by_step: dict[int, set[str]] = {}
    for trace in traces:
        step = int(trace.get("step", 0))
        if step <= 1:
            if (
                trace.get("status") == "candidate"
                and trace.get("candidate_ids")
            ):
                latest_ids_by_step[step] = set(
                    map(str, trace.get("candidate_ids", []))
                )
            continue
        parent_id = (trace.get("arguments") or {}).get("candidate_id")
        prior_ids = latest_ids_by_step.get(step - 1, set())
        if trace.get("status") == "candidate":
            if prior_ids and parent_id and str(parent_id) not in prior_ids:
                errors += 1
        elif prior_ids and parent_id and str(parent_id) not in prior_ids:
            errors += 1
        if trace.get("status") == "candidate" and trace.get("candidate_ids"):
            latest_ids_by_step[step] = set(
                map(str, trace.get("candidate_ids", []))
            )
    return errors


def analyze_trajectory_suite(
    *,
    payloads: list[dict[str, Any]],
    tasks: list[Task],
    bootstrap_iterations: int = 4000,
) -> dict[str, Any]:
    tasks_by_id = {task.task_id: task for task in tasks}
    records = _records(payloads, tasks, set(TRAJECTORY_ARM_ORDER))
    models = sorted({record["model"] for record in records})

    progress = {}
    for record in records:
        task = tasks_by_id[record["task_id"]]
        reached = (
            _molhands_reached_step(record, task)
            if record["arm"] == "molhands"
            else _final_reached_step(record, task)
        )
        progress[id(record)] = reached

    by_length = {}
    seed_counter = 0
    for length in TRAJECTORY_LENGTH_ORDER:
        by_length[str(length)] = {}
        for arm in TRAJECTORY_ARM_ORDER:
            seed_counter += 1
            selected = [
                record
                for record in records
                if record["arm"] == arm
                and len(tasks_by_id[record["task_id"]].steps) == length
            ]
            summary_payload = _rate_summary(
                selected,
                tasks_by_id=tasks_by_id,
                iterations=bootstrap_iterations,
                seed=20261218 + seed_counter,
            )
            ratios = [
                progress[id(record)]
                / len(tasks_by_id[record["task_id"]].steps)
                for record in selected
            ]
            summary_payload["mean_completed_prefix"] = (
                fmean(ratios) if ratios else None
            )
            summary_payload["completed_step_counts"] = dict(
                sorted(
                    Counter(progress[id(record)] for record in selected).items()
                )
            )
            by_length[str(length)][arm] = summary_payload

    by_model = {}
    for model_index, model in enumerate(models):
        by_model[model] = {}
        for arm_index, arm in enumerate(TRAJECTORY_ARM_ORDER):
            selected = [
                record
                for record in records
                if record["model"] == model and record["arm"] == arm
            ]
            cell = _rate_summary(
                selected,
                tasks_by_id=tasks_by_id,
                iterations=bootstrap_iterations,
                seed=20261219 + model_index * 10 + arm_index,
            )
            ratios = [
                progress[id(record)]
                / len(tasks_by_id[record["task_id"]].steps)
                for record in selected
            ]
            cell["mean_completed_prefix"] = fmean(ratios) if ratios else None
            by_model[model][arm] = cell

    by_model_by_length = {}
    for model_index, model in enumerate(models):
        by_model_by_length[model] = {}
        for length_index, length in enumerate(TRAJECTORY_LENGTH_ORDER):
            by_model_by_length[model][str(length)] = {}
            for arm_index, arm in enumerate(TRAJECTORY_ARM_ORDER):
                selected = [
                    record
                    for record in records
                    if record["model"] == model
                    and record["arm"] == arm
                    and len(tasks_by_id[record["task_id"]].steps) == length
                ]
                cell = _rate_summary(
                    selected,
                    tasks_by_id=tasks_by_id,
                    iterations=bootstrap_iterations,
                    seed=20261220
                    + model_index * 100
                    + length_index * 10
                    + arm_index,
                )
                ratios = [
                    progress[id(record)]
                    / len(tasks_by_id[record["task_id"]].steps)
                    for record in selected
                ]
                cell["mean_completed_prefix"] = (
                    fmean(ratios) if ratios else None
                )
                by_model_by_length[model][str(length)][arm] = cell

    linkage = {}
    for model in models:
        selected = [
            record
            for record in records
            if record["model"] == model and record["arm"] == "molhands"
        ]
        linkage[model] = {
            "tasks": len(selected),
            "tasks_with_state_link_error": sum(
                _state_link_errors(record) > 0 for record in selected
            ),
            "link_errors": sum(
                _state_link_errors(record) for record in selected
            ),
        }

    paired = _paired_summary(
        records,
        tasks_by_id=tasks_by_id,
        full_arm="molhands",
        comparison_arm="rdkit_code",
        iterations=bootstrap_iterations,
        seed=20261221,
    )

    return {
        "schema_version": "molhands-trajectory-followup-analysis.v1",
        "task_count": len(tasks),
        "models": models,
        "arms": list(TRAJECTORY_ARM_ORDER),
        "by_length": by_length,
        "by_model": by_model,
        "by_model_by_length": by_model_by_length,
        "molhands_state_links": linkage,
        "paired_molhands_difference": paired,
    }


def _normalized_arguments(arguments: dict[str, Any]) -> dict[str, Any]:
    return {
        key: value
        for key, value in arguments.items()
        if key not in {"candidate_id", "molecule_id"}
    }


def replay_molhands_records(
    *,
    payloads: list[dict[str, Any]],
    tasks: list[Task],
) -> dict[str, Any]:
    """Re-execute recorded MolHands actions in the current frozen environment."""

    tasks_by_id = {task.task_id: task for task in tasks}
    records = [
        record
        for payload in payloads
        for record in payload.get("runs", [])
        if record.get("arm") == "molhands"
        and record.get("task_id") in tasks_by_id
    ]

    replay_results = []
    for record in records:
        task = tasks_by_id[record["task_id"]]
        traces = record.get("tool_traces", [])
        if not traces:
            replay_results.append(
                {
                    "task_id": task.task_id,
                    "model": record["model"],
                    "seed": record["seed"],
                    "traces": 0,
                    "matched": False,
                    "reason": "no tool traces",
                }
            )
            continue

        _payload, editor, temporary = build_task_context(
            task, include_templates=True, include_operations=True
        )
        try:
            parent_id = _payload["parents"][0]["candidate_id"]
            id_map: dict[str, str] = {}
            matched = True
            reason = None
            for trace_payload in traces:
                trace = ToolTrace.model_validate(trace_payload)
                action = trace.action
                arguments = dict(trace.arguments)
                if action == "reject":
                    if trace.status == "candidate" or trace.structures:
                        matched = False
                        reason = "reject trace unexpectedly carried a structure"
                        break
                    continue
                old_candidate_id = arguments.get("candidate_id")
                if old_candidate_id is not None:
                    old_text = str(old_candidate_id)
                    if old_text not in id_map:
                        if id_map:
                            matched = False
                            reason = "unmapped candidate_id"
                            break
                        id_map[old_text] = parent_id
                    arguments["candidate_id"] = id_map[old_text]
                _replayed_submission, replayed_trace = _execute_action(
                    editor,
                    {"action": action, "arguments": arguments},
                    step=trace.step,
                    task=task,
                )
                original_structures = _canonical_set(trace.structures)
                replayed_structures = _canonical_set(
                    replayed_trace.structures
                )
                if original_structures != replayed_structures:
                    matched = False
                    reason = (
                        f"structure mismatch step {trace.step}: "
                        f"{sorted(original_structures)} != "
                        f"{sorted(replayed_structures)}"
                    )
                    break
                if trace.status == "candidate":
                    replay_candidates = dict(
                        zip(
                            replayed_trace.candidate_ids,
                            replayed_trace.structures,
                        )
                    )
                    by_structure: dict[str, str] = {}
                    for candidate_id, smiles in replay_candidates.items():
                        canonical = _canonical(smiles)
                        if canonical:
                            by_structure[canonical] = candidate_id
                    for old_id, smiles in zip(
                        trace.candidate_ids, trace.structures
                    ):
                        canonical = _canonical(smiles)
                        if canonical and canonical in by_structure:
                            id_map[str(old_id)] = by_structure[canonical]
            replay_results.append(
                {
                    "task_id": task.task_id,
                    "model": record["model"],
                    "seed": record["seed"],
                    "traces": len(traces),
                    "matched": matched,
                    "reason": reason,
                }
            )
        finally:
            temporary.cleanup()

    by_model = {}
    for model in sorted({record["model"] for record in records}):
        selected = [
            result for result in replay_results if result["model"] == model
        ]
        by_model[model] = {
            "records": len(selected),
            "matched": sum(result["matched"] for result in selected),
            "mismatched": sum(not result["matched"] for result in selected),
        }
    return {
        "schema_version": "molhands-offline-replay-audit.v1",
        "records": len(replay_results),
        "matched": sum(result["matched"] for result in replay_results),
        "mismatched": sum(not result["matched"] for result in replay_results),
        "traces": sum(result["traces"] for result in replay_results),
        "by_model": by_model,
        "mismatches": [
            result for result in replay_results if not result["matched"]
        ],
    }


def analyze_original_state_links(
    *,
    payloads: list[dict[str, Any]],
    tasks: list[Task],
) -> dict[str, Any]:
    tasks_by_id = {task.task_id: task for task in tasks}
    output = {}
    for model in sorted(
        {
            record["model"]
            for payload in payloads
            for record in payload.get("runs", [])
        }
    ):
        selected = [
            record
            for payload in payloads
            for record in payload.get("runs", [])
            if record["model"] == model
            and record["arm"] == "molhands"
            and record["task_id"] in tasks_by_id
            and tasks_by_id[record["task_id"]].family == "multistep"
        ]
        output[model] = {
            "tasks": len(selected),
            "tasks_with_state_link_error": sum(
                _state_link_errors(record) > 0 for record in selected
            ),
            "link_errors": sum(
                _state_link_errors(record) for record in selected
            ),
        }
    return output


def render_report(payload: dict[str, Any]) -> str:
    lines = [
        "# MolHands follow-up analysis",
        "",
        "## Size-balanced local edits",
        "",
        "| parent heavy atoms | free-form | RDKit code | RDKit MCP | MolHands |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    size = payload["size"]
    for bin_label in SIZE_BIN_ORDER:
        cells = size["by_bin"][bin_label]
        values = []
        for arm in SIZE_ARM_ORDER:
            cell = cells[arm]
            values.append(
                f"{cell['success']}/{cell['evaluations']} "
                f"({cell['rate']:.1%})"
            )
        lines.append(f"| {bin_label} | " + " | ".join(values) + " |")

    lines.extend(
        [
            "",
            "### Outcome decomposition on the size-balanced suite",
            "",
            "| interface | exact | valid but wrong | invalid or failed |",
            "| --- | ---: | ---: | ---: |",
        ]
    )
    for arm in SIZE_ARM_ORDER:
        cell = size["overall"][arm]
        status = cell["status"]
        invalid = status.get("invalid", 0) + status.get("failed", 0)
        lines.append(
            f"| `{arm}` | {status.get('success', 0)}/"
            f"{cell['evaluations']} | "
            f"{status.get('valid_but_wrong', 0)}/"
            f"{cell['evaluations']} | "
            f"{invalid}/{cell['evaluations']} |"
        )

    lines.extend(
        [
            "",
            "| paired comparison | MolHands difference | 95% CI |",
            "| --- | ---: | ---: |",
        ]
    )
    for arm, cell in size["paired_molhands_difference"].items():
        low, high = cell["difference_ci95"]
        lines.append(
            f"| MolHands - `{arm}` | {cell['mean_difference']:+.1%} | "
            f"{low:+.1%} to {high:+.1%} |"
        )

    lines.extend(
        [
            "",
            "## Trajectory gradients",
            "",
            (
                "`mean prefix` is the average fraction of the requested "
                "intermediate states reached before the final step."
            ),
            "",
            (
                "| steps | RDKit code final | MolHands final | "
                "RDKit code mean prefix | MolHands mean prefix |"
            ),
            "| ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    trajectory = payload["trajectory"]
    for length in TRAJECTORY_LENGTH_ORDER:
        cells = trajectory["by_length"][str(length)]
        code = cells["rdkit_code"]
        molhands = cells["molhands"]
        lines.append(
            f"| {length} | {code['success']}/{code['evaluations']} "
            f"({code['rate']:.1%}) | "
            f"{molhands['success']}/{molhands['evaluations']} "
            f"({molhands['rate']:.1%}) | "
            f"{code['mean_completed_prefix']:.1%} | "
            f"{molhands['mean_completed_prefix']:.1%} |"
        )

    if payload.get("mixed_trajectory"):
        lines.extend(
            [
                "",
                "### Mixed-operation trajectory gradients",
                "",
                (
                    "| steps | RDKit code final | MolHands final | "
                    "RDKit code mean prefix | MolHands mean prefix |"
                ),
                "| ---: | ---: | ---: | ---: | ---: |",
            ]
        )
        mixed = payload["mixed_trajectory"]
        for length in TRAJECTORY_LENGTH_ORDER:
            cells = mixed["by_length"][str(length)]
            code = cells["rdkit_code"]
            molhands = cells["molhands"]
            lines.append(
                f"| {length} | {code['success']}/{code['evaluations']} "
                f"({code['rate']:.1%}) | "
                f"{molhands['success']}/{molhands['evaluations']} "
                f"({molhands['rate']:.1%}) | "
                f"{code['mean_completed_prefix']:.1%} | "
                f"{molhands['mean_completed_prefix']:.1%} |"
            )
        paired = mixed.get("paired_molhands_difference")
        if paired:
            low, high = paired["difference_ci95"]
            lines.extend(
                [
                    "",
                    (
                        f"Paired MolHands minus RDKit code difference: "
                        f"{paired['mean_difference']:+.1%} "
                        f"(95% CI {low:+.1%} to {high:+.1%})."
                    ),
                ]
            )

    lines.extend(
        [
            "",
            "## MolHands trajectory state links",
            "",
            "| model | tasks | tasks with stale or unlinked state | link errors |",
            "| --- | ---: | ---: | ---: |",
        ]
    )
    for model, cell in trajectory["molhands_state_links"].items():
        lines.append(
            f"| `{model}` | {cell['tasks']} | "
            f"{cell['tasks_with_state_link_error']} | {cell['link_errors']} |"
        )

    replay = payload["replay"]
    lines.extend(
        [
            "",
            "## Offline action replay",
            "",
            (
                f"Replayed {replay['matched']}/{replay['records']} recorded "
                f"MolHands runs across {replay['traces']} tool traces."
            ),
            "",
            "| model | records | matched | mismatched |",
            "| --- | ---: | ---: | ---: |",
        ]
    )
    for model, cell in replay["by_model"].items():
        lines.append(
            f"| `{model}` | {cell['records']} | "
            f"{cell['matched']} | {cell['mismatched']} |"
        )

    lines.extend(
        [
            "",
            "## Original multi-step state links",
            "",
            "| model | tasks | tasks with stale or unlinked state | link errors |",
            "| --- | ---: | ---: | ---: |",
        ]
    )
    for model, cell in payload[
        "original_multistep_state_links"
    ].items():
        lines.append(
            f"| `{model}` | {cell['tasks']} | "
            f"{cell['tasks_with_state_link_error']} | {cell['link_errors']} |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size-results", type=Path, required=True)
    parser.add_argument("--size-tasks", type=Path, required=True)
    parser.add_argument("--trajectory-results", type=Path, required=True)
    parser.add_argument("--trajectory-tasks", type=Path, required=True)
    parser.add_argument("--mixed-trajectory-results", type=Path)
    parser.add_argument("--mixed-trajectory-tasks", type=Path)
    parser.add_argument("--original-results", type=Path, required=True)
    parser.add_argument("--original-tasks", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--json-output", type=Path, required=True)
    parser.add_argument("--bootstrap-iterations", type=int, default=4000)
    args = parser.parse_args()

    size_tasks = load_tasks(args.size_tasks)
    trajectory_tasks = load_tasks(args.trajectory_tasks)
    original_tasks = load_tasks(args.original_tasks)
    size_payloads = _load_run_payloads(
        list(args.size_results.glob("*/seed-*/results.json"))
    )
    trajectory_payloads = _load_run_payloads(
        list(args.trajectory_results.glob("*/seed-*/results.json"))
    )
    mixed_payloads = []
    mixed_tasks = []
    if (
        args.mixed_trajectory_results is not None
        or args.mixed_trajectory_tasks is not None
    ):
        if (
            args.mixed_trajectory_results is None
            or args.mixed_trajectory_tasks is None
        ):
            parser.error(
                "--mixed-trajectory-results and "
                "--mixed-trajectory-tasks must be supplied together"
            )
        mixed_tasks = load_tasks(args.mixed_trajectory_tasks)
        mixed_payloads = _load_run_payloads(
            list(
                args.mixed_trajectory_results.glob("*/seed-*/results.json")
            )
        )
    original_payloads = _load_run_payloads(
        list(args.original_results.glob("*/seed-*/results.json"))
    )
    payload = {
        "size": analyze_size_suite(
            payloads=size_payloads,
            tasks=size_tasks,
            bootstrap_iterations=args.bootstrap_iterations,
        ),
        "trajectory": analyze_trajectory_suite(
            payloads=trajectory_payloads,
            tasks=trajectory_tasks,
            bootstrap_iterations=args.bootstrap_iterations,
        ),
        "mixed_trajectory": analyze_trajectory_suite(
            payloads=mixed_payloads,
            tasks=mixed_tasks,
            bootstrap_iterations=args.bootstrap_iterations,
        )
        if mixed_payloads
        else None,
        "replay": replay_molhands_records(
            payloads=original_payloads,
            tasks=original_tasks,
        ),
        "original_multistep_state_links": analyze_original_state_links(
            payloads=original_payloads,
            tasks=original_tasks,
        ),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.json_output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render_report(payload), encoding="utf-8")
    args.json_output.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True)
        + "\n",
        encoding="utf-8",
    )
    print(args.output)


if __name__ == "__main__":
    main()
