"""Run paired model experiments and replay saved submissions offline."""

from __future__ import annotations

import hashlib
import json
import statistics
from collections import Counter
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from .adapters import ADAPTERS, PROMPT_VERSION, AdapterContext, JSONModelClient
from .models import (
    EvaluationResult,
    ModelCallTrace,
    ModelRunRecord,
    Submission,
    Task,
    ToolTrace,
)
from .oracles import evaluate_submission

RESULT_SCHEMA_VERSION = "molhands-model-results.v1"
MANIFEST_SCHEMA_VERSION = "molhands-model-run-manifest.v1"


def select_stratified_tasks(tasks: list[Task], limit: int) -> list[Task]:
    """Select roughly one task from each family without leaking oracle data."""

    if limit <= 0 or limit >= len(tasks):
        return list(tasks)
    preferred_families = [
        "atom_edit",
        "bond_edit",
        "substructure_replace",
        "fused_ring",
        "multistep",
        "stereo_edit",
        "reject",
        "fused_search",
    ]
    output: list[Task] = []
    for family in preferred_families:
        task = next((item for item in tasks if item.family == family), None)
        if task is not None:
            output.append(task)
        if len(output) == limit:
            return output
    for task in tasks:
        if task not in output:
            output.append(task)
        if len(output) == limit:
            break
    return output


def task_set_sha256(tasks: Iterable[Task]) -> str:
    payload = "\n".join(
        json.dumps(task.model_dump(mode="json"), sort_keys=True)
        for task in tasks
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _run_one(
    *,
    task: Task,
    arm: str,
    task_index: int,
    arm_index: int,
    client: JSONModelClient,
    seed: int,
    max_tokens: int,
    max_semantic_corrections: int,
) -> tuple[int, int, ModelRunRecord]:
    adapter = ADAPTERS[arm]()
    result = adapter.submit(
        task,
        AdapterContext(
            client=client,
            state_dir=Path(".molhands-benchmark"),
            seed=seed,
            max_tokens=max_tokens,
            max_semantic_corrections=max_semantic_corrections,
        ),
    )
    evaluation = evaluate_submission(
        task,
        result.submission,
        baseline=f"{getattr(client, 'model', 'model')}:{arm}",
    )
    call_count = len(result.calls)
    input_tokens = sum(call.usage.input_tokens for call in result.calls)
    output_tokens = sum(call.usage.output_tokens for call in result.calls)
    known_costs = [
        call.estimated_cost
        for call in result.calls
        if call.estimated_cost is not None
    ]
    metadata = {
        **result.metadata,
        "call_count": call_count,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": input_tokens + output_tokens,
        "estimated_cost": (
            sum(known_costs) if len(known_costs) == call_count else None
        ),
        "prompt_version": PROMPT_VERSION,
    }
    record = ModelRunRecord(
        task_id=task.task_id,
        family=task.family,
        model=getattr(client, "model", "model"),
        arm=arm,  # type: ignore[arg-type]
        seed=seed,
        submission=result.submission,
        evaluation=evaluation,
        calls=result.calls,
        tool_traces=result.tool_traces,
        metadata=metadata,
    )
    return task_index, arm_index, record


def run_model_experiment(
    tasks: list[Task],
    *,
    client: JSONModelClient,
    arms: list[str],
    output: Path,
    seed: int = 0,
    max_tokens: int = 1200,
    max_semantic_corrections: int = 2,
    workers: int = 1,
    progress: Callable[[int, int, Task, str, EvaluationResult], None] | None = None,
) -> dict[str, Any]:
    unknown = sorted(set(arms) - set(ADAPTERS))
    if unknown:
        raise ValueError("unknown model arms: " + ", ".join(unknown))
    if not arms:
        raise ValueError("at least one model arm is required")

    started_at = datetime.now(UTC).isoformat(timespec="seconds")
    output.mkdir(parents=True, exist_ok=True)
    jobs = [
        (task, arm, task_index, arm_index)
        for task_index, task in enumerate(tasks)
        for arm_index, arm in enumerate(arms)
    ]
    completed: list[tuple[int, int, ModelRunRecord]] = []

    def handle(future) -> None:
        task_index, arm_index, record = future.result()
        completed.append((task_index, arm_index, record))
        if progress is not None:
            task = tasks[task_index]
            progress(
                len(completed),
                len(jobs),
                task,
                record.arm,
                record.evaluation,
            )

    if workers <= 1:
        for task_index, task in enumerate(tasks):
            for arm_index, arm in enumerate(arms):
                handle(
                    _ImmediateFuture(
                        _run_one(
                            task=task,
                            arm=arm,
                            task_index=task_index,
                            arm_index=arm_index,
                            client=client,
                            seed=seed,
                            max_tokens=max_tokens,
                            max_semantic_corrections=max_semantic_corrections,
                        )
                    )
                )
    else:
        with ThreadPoolExecutor(max_workers=workers) as executor:
            futures = [
                executor.submit(
                    _run_one,
                    task=task,
                    arm=arm,
                    task_index=task_index,
                    arm_index=arm_index,
                    client=client,
                    seed=seed,
                    max_tokens=max_tokens,
                    max_semantic_corrections=max_semantic_corrections,
                )
                for task, arm, task_index, arm_index in jobs
            ]
            for future in as_completed(futures):
                handle(future)

    records = [
        record
        for _task_index, _arm_index, record in sorted(
            completed,
            key=lambda item: (item[0], item[1]),
        )
    ]
    payload = _build_payload(
        tasks=tasks,
        records=records,
        client=client,
        arms=arms,
        started_at=started_at,
        seed=seed,
        max_tokens=max_tokens,
        max_semantic_corrections=max_semantic_corrections,
        workers=workers,
        replay=False,
    )
    write_model_outputs(output, payload)
    return payload


class _ImmediateFuture:
    def __init__(self, value):
        self._value = value

    def result(self):
        return self._value


def _build_payload(
    *,
    tasks: list[Task],
    records: list[ModelRunRecord],
    client: JSONModelClient,
    arms: list[str],
    started_at: str,
    seed: int,
    max_tokens: int,
    max_semantic_corrections: int,
    workers: int,
    replay: bool,
) -> dict[str, Any]:
    manifest = {
        "schema_version": MANIFEST_SCHEMA_VERSION,
        "created_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "model": getattr(client, "model", "model"),
        "wire_api": getattr(client, "wire_api", "chat_completions"),
        "extra_body": dict(getattr(client, "extra_body", {})),
        "prompt_version": PROMPT_VERSION,
        "temperature": 0.0,
        "seed": seed,
        "max_tokens": max_tokens,
        "max_semantic_corrections": max_semantic_corrections,
        "network_retries": 3,
        "workers": workers,
        "task_count": len(tasks),
        "task_ids": [task.task_id for task in tasks],
        "task_set_sha256": task_set_sha256(tasks),
        "arms": arms,
    }
    runs = [record.model_dump(mode="json") for record in records]
    return {
        "schema_version": RESULT_SCHEMA_VERSION,
        "run_id": (
            f"MH-{datetime.now(UTC).strftime('%Y%m%dT%H%M%SZ')}"
            f"-{'replay' if replay else 'model'}"
        ),
        "started_at": started_at,
        "finished_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "replay": replay,
        "manifest": manifest,
        "summaries": summarize_model_runs(records),
        "runs": runs,
    }


def summarize_model_runs(records: list[ModelRunRecord]) -> dict[str, Any]:
    summaries: dict[str, Any] = {}
    for arm in sorted({record.arm for record in records}):
        selected = [record for record in records if record.arm == arm]
        status = Counter(record.evaluation.status for record in selected)
        by_family: dict[str, Any] = {}
        for family in sorted({record.family for record in selected}):
            family_records = [
                record for record in selected if record.family == family
            ]
            family_status = Counter(
                record.evaluation.status for record in family_records
            )
            by_family[family] = {
                "total": len(family_records),
                "success": sum(
                    record.evaluation.semantic_success
                    for record in family_records
                ),
                "success_rate": (
                    sum(
                        record.evaluation.semantic_success
                        for record in family_records
                    )
                    / len(family_records)
                ),
                "status": dict(family_status),
            }

        total = len(selected)
        success = sum(record.evaluation.semantic_success for record in selected)
        calls = sum(
            int(record.metadata.get("call_count", 0)) for record in selected
        )
        input_tokens = sum(
            int(record.metadata.get("input_tokens", 0)) for record in selected
        )
        output_tokens = sum(
            int(record.metadata.get("output_tokens", 0)) for record in selected
        )
        known_costs = [
            float(value)
            for record in selected
            if (value := record.metadata.get("estimated_cost")) is not None
        ]
        tool_error_runs = [
            record
            for record in selected
            if int(record.metadata.get("tool_errors_before_success", 0)) > 0
        ]
        recovered_runs = [
            record
            for record in tool_error_runs
            if bool(record.metadata.get("recovered_from_tool_error"))
        ]
        correction_runs = [
            record
            for record in selected
            if int(record.metadata.get("semantic_corrections", 0)) > 0
        ]
        recovered_after_correction = [
            record
            for record in correction_runs
            if record.evaluation.semantic_success
        ]
        summaries[arm] = {
            "total": total,
            "success": success,
            "success_rate": success / total if total else 0.0,
            "valid_but_wrong": status.get("valid_but_wrong", 0),
            "invalid": status.get("invalid", 0),
            "wrong_rejection": status.get("wrong_rejection", 0),
            "rejection_mismatch": status.get("rejection_mismatch", 0),
            "failed": status.get("failed", 0),
            "status": dict(status),
            "by_family": by_family,
            "call_count": calls,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": input_tokens + output_tokens,
            "estimated_cost": (
                sum(known_costs) if len(known_costs) == total else None
            ),
            "cost_known_runs": len(known_costs),
            "tool_error_runs": len(tool_error_runs),
            "tool_error_recovered_runs": len(recovered_runs),
            "tool_error_recovery_rate": (
                len(recovered_runs) / len(tool_error_runs)
                if tool_error_runs
                else None
            ),
            "correction_runs": len(correction_runs),
            "correction_success_runs": len(recovered_after_correction),
            "correction_success_rate": (
                len(recovered_after_correction) / len(correction_runs)
                if correction_runs
                else None
            ),
            "average_calls_per_task": calls / total if total else 0.0,
        }
    return summaries


def write_model_outputs(output: Path, payload: dict[str, Any]) -> None:
    output.mkdir(parents=True, exist_ok=True)
    (output / "results.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (output / "manifest.json").write_text(
        json.dumps(
            payload["manifest"],
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    with (output / "model_calls.jsonl").open("w", encoding="utf-8") as handle:
        for run in payload["runs"]:
            for call in run["calls"]:
                handle.write(
                    json.dumps(
                        {
                            "task_id": run["task_id"],
                            "family": run["family"],
                            "arm": run["arm"],
                            "seed": run["seed"],
                            **call,
                        },
                        ensure_ascii=False,
                        sort_keys=True,
                    )
                    + "\n"
                )
    (output / "REPORT.md").write_text(
        _render_model_report(payload),
        encoding="utf-8",
    )


def merge_infrastructure_retries(
    base_payload: dict[str, Any],
    retry_payloads: list[dict[str, Any]],
    *,
    output: Path,
) -> dict[str, Any]:
    """Replace only failed model cells caused by transport infrastructure."""

    retries: dict[tuple[str, str], dict[str, Any]] = {}
    for payload in retry_payloads:
        if payload["manifest"]["model"] != base_payload["manifest"]["model"]:
            raise ValueError("retry model does not match the base run")
        for run in payload.get("runs", []):
            retries[(run["task_id"], run["arm"])] = run

    merged = json.loads(json.dumps(base_payload))
    replaced = []
    for index, run in enumerate(merged["runs"]):
        if run["evaluation"]["status"] != "failed":
            continue
        error_types = {
            str(call.get("error_type"))
            for call in run.get("calls", [])
            if call.get("error_type")
        }
        message = str(run.get("submission", {}).get("message") or "")
        infrastructure = (
            "ModelClientError" in error_types
            or "TimeoutExpired" in error_types
            or message.startswith("ModelClientError:")
        )
        if not infrastructure:
            continue
        replacement = retries.get((run["task_id"], run["arm"]))
        if replacement is None:
            continue
        merged["runs"][index] = replacement
        replaced.append(
            {
                "task_id": run["task_id"],
                "arm": run["arm"],
                "status": replacement["evaluation"]["status"],
            }
        )

    records = [
        ModelRunRecord.model_validate(run)
        for run in merged["runs"]
    ]
    merged["summaries"] = summarize_model_runs(records)
    merged["finished_at"] = datetime.now(UTC).isoformat(timespec="seconds")
    merged["retry_merge"] = {
        "replaced": replaced,
        "remaining_failed": sum(
            run["evaluation"]["status"] == "failed"
            for run in merged["runs"]
        ),
    }
    write_model_outputs(output, merged)
    return merged["retry_merge"]


def aggregate_model_suite(
    runs: list[dict[str, Any]],
    *,
    tasks: list[Task],
    models: list[str],
    seeds: list[int],
    arms: list[str],
    model_costs: dict[str, tuple[float | None, float | None]] | None = None,
) -> dict[str, Any]:
    task_families = Counter(task.family for task in tasks)
    domains = sorted(
        {
            tag.split(":", 1)[1]
            for task in tasks
            for tag in task.tags
            if tag.startswith("domain:")
        }
    )
    aggregates: dict[str, Any] = {}
    for model in models:
        aggregates[model] = {}
        for arm in arms:
            matching = [
                run
                for run in runs
                if run["manifest"]["model"] == model
                and arm in run["manifest"]["arms"]
            ]
            seed_rates = [
                float(run["summaries"][arm]["success_rate"])
                for run in matching
                if arm in run["summaries"]
            ]
            total = sum(
                int(run["summaries"][arm]["total"])
                for run in matching
                if arm in run["summaries"]
            )
            success = sum(
                int(run["summaries"][arm]["success"])
                for run in matching
                if arm in run["summaries"]
            )
            status: Counter[str] = Counter()
            calls = 0
            input_tokens = 0
            output_tokens = 0
            tokens = 0
            known_cost = 0.0
            cost_runs = 0
            correction_runs = 0
            by_family: dict[str, dict[str, int]] = {}
            by_domain: dict[str, dict[str, int]] = {
                domain: {"success": 0, "total": 0} for domain in domains
            }
            for run in matching:
                if arm not in run["summaries"]:
                    continue
                summary = run["summaries"][arm]
                status.update(summary["status"])
                calls += int(summary["call_count"])
                input_tokens += int(summary.get("input_tokens", 0))
                output_tokens += int(summary.get("output_tokens", 0))
                tokens += int(summary["total_tokens"])
                correction_runs += int(summary["correction_runs"])
                if summary.get("estimated_cost") is not None:
                    known_cost += float(summary["estimated_cost"])
                    cost_runs += 1
                for family, family_summary in summary["by_family"].items():
                    target = by_family.setdefault(
                        family,
                        {"success": 0, "total": 0},
                    )
                    target["success"] += int(family_summary["success"])
                    target["total"] += int(family_summary["total"])
                for result in run["runs"]:
                    if result["arm"] != arm:
                        continue
                    for tag in next(
                        task.tags for task in tasks if task.task_id == result["task_id"]
                    ):
                        if not tag.startswith("domain:"):
                            continue
                        domain = tag.split(":", 1)[1]
                        by_domain[domain]["total"] += 1
                        by_domain[domain]["success"] += int(
                            result["evaluation"]["semantic_success"]
                        )
            aggregates[model][arm] = {
                "runs": len(matching),
                "total": total,
                "success": success,
                "success_rate": success / total if total else 0.0,
                "seed_mean_success_rate": (
                    statistics.fmean(seed_rates) if seed_rates else 0.0
                ),
                "seed_stdev_success_rate": (
                    statistics.stdev(seed_rates) if len(seed_rates) > 1 else 0.0
                ),
                "status": dict(status),
                "by_family": by_family,
                "by_domain": by_domain,
                "call_count": calls,
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_tokens": tokens,
                "correction_runs": correction_runs,
                "estimated_cost": _suite_estimated_cost(
                    model=model,
                    input_tokens=input_tokens,
                    output_tokens=output_tokens,
                    known_cost=known_cost,
                    known_cost_runs=cost_runs,
                    run_count=len(matching),
                    model_costs=model_costs,
                ),
            }

    advantages: dict[str, dict[str, float]] = {}
    for model in models:
        if "molhands" not in aggregates[model]:
            continue
        molhands_rate = aggregates[model]["molhands"]["seed_mean_success_rate"]
        advantages[model] = {
            arm: molhands_rate
            - aggregates[model][arm]["seed_mean_success_rate"]
            for arm in arms
            if arm != "molhands"
        }

    return {
        "schema_version": "molhands-model-suite.v1",
        "models": models,
        "seeds": seeds,
        "arms": arms,
        "task_count": len(tasks),
        "task_families": dict(sorted(task_families.items())),
        "task_set_sha256": task_set_sha256(tasks),
        "aggregates": aggregates,
        "molhands_advantage_over_arm_success_rate": advantages,
    }


def _suite_estimated_cost(
    *,
    model: str,
    input_tokens: int,
    output_tokens: int,
    known_cost: float,
    known_cost_runs: int,
    run_count: int,
    model_costs: dict[str, tuple[float | None, float | None]] | None,
) -> float | None:
    if run_count and known_cost_runs == run_count:
        return known_cost
    if not model_costs or model not in model_costs:
        return None
    input_price, output_price = model_costs[model]
    if input_price is None or output_price is None:
        return None
    return (
        input_tokens * input_price + output_tokens * output_price
    ) / 1_000_000


def _render_suite_report(payload: dict[str, Any]) -> str:
    lines = [
        "# MolHands multi-model holdout suite",
        "",
        (
            f"Models: {', '.join(f'`{model}`' for model in payload['models'])}; "
            f"seeds: {payload['seeds']}; tasks: {payload['task_count']}"
        ),
        "",
        f"Task-set SHA-256: `{payload['task_set_sha256']}`",
        "",
        "## Task coverage",
        "",
        "| family | tasks |",
        "| --- | ---: |",
    ]
    lines.extend(
        f"| {family} | {count} |"
        for family, count in payload.get("task_families", {}).items()
    )
    lines.extend(
        [
            "",
            (
                "Interpret this suite only over the families listed above. "
                "A local-edit split is not an overall capability ranking "
                "against a chemistry MCP surface that may expose different "
                "operations."
            ),
            "",
            "## Overall",
            "",
            (
                "| model | arm | pooled success | seed mean | seed stdev | "
                "valid but wrong | invalid | rejection errors | calls | "
                "tokens | cost |"
            ),
            (
                "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | "
                "---: | ---: | ---: |"
            ),
        ]
    )
    for model in payload["models"]:
        for arm in payload["arms"]:
            summary = payload["aggregates"][model][arm]
            rejection_errors = summary["status"].get(
                "wrong_rejection", 0
            ) + summary["status"].get("rejection_mismatch", 0)
            lines.append(
                f"| `{model}` | {arm} | {summary['success']}/{summary['total']} "
                f"({summary['success_rate']:.1%}) | "
                f"{summary['seed_mean_success_rate']:.1%} | "
                f"{summary['seed_stdev_success_rate']:.1%} | "
                f"{summary['status'].get('valid_but_wrong', 0)} | "
                f"{summary['status'].get('invalid', 0)} | "
                f"{rejection_errors} | {summary['call_count']} | "
                f"{summary['total_tokens']} | {_format_cost(summary)} |"
            )

    domains = sorted(
        {
            domain
            for model in payload["models"]
            for arm in payload["arms"]
            for domain in payload["aggregates"][model][arm]["by_domain"]
        }
    )
    if domains:
        lines.extend(
            [
                "",
                "## Real-molecule domains",
                "",
                "| model | arm | " + " | ".join(domains) + " |",
                "| --- | --- | " + " | ".join("---:" for _ in domains) + " |",
            ]
        )
        for model in payload["models"]:
            for arm in payload["arms"]:
                summary = payload["aggregates"][model][arm]
                values = []
                for domain in domains:
                    item = summary["by_domain"][domain]
                    values.append(f"{item['success']}/{item['total']}")
                lines.append(
                    f"| `{model}` | {arm} | " + " | ".join(values) + " |"
                )

    lines.extend(["", "## MolHands paired advantage", ""])
    for model, values in payload[
        "molhands_advantage_over_arm_success_rate"
    ].items():
        rendered = ", ".join(
            f"{arm} {value:+.1%}" for arm, value in values.items()
        )
        lines.append(f"- `{model}`: {rendered}.")
    lines.append("")
    return "\n".join(lines)


def write_model_suite(
    output: Path,
    payload: dict[str, Any],
) -> None:
    output.mkdir(parents=True, exist_ok=True)
    (output / "suite.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (output / "SUMMARY.md").write_text(
        _render_suite_report(payload),
        encoding="utf-8",
    )


def _format_rate(value: float | None) -> str:
    return "N/A" if value is None else f"{value:.1%}"


def _format_cost(summary: dict[str, Any]) -> str:
    cost = summary.get("estimated_cost")
    return "N/A" if cost is None else f"¥{cost:.6f}"


def _render_model_report(payload: dict[str, Any]) -> str:
    manifest = payload["manifest"]
    summaries = payload["summaries"]
    arms = manifest["arms"]
    lines = [
        "# MolHands paired model-edit experiment",
        "",
        f"Run: `{payload['run_id']}`",
        "",
        f"Model: `{manifest['model']}`",
        "",
        (
            f"Tasks: {manifest['task_count']}; temperature: "
            f"{manifest['temperature']}; seed: `{manifest['seed']}`"
        ),
        "",
        "## Overall",
        "",
        (
            "| arm | semantic success | rate | valid but wrong | invalid | "
            "rejection errors | failed | calls | tokens | cost |"
        ),
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for arm in arms:
        summary = summaries[arm]
        rejection_errors = (
            summary["wrong_rejection"] + summary["rejection_mismatch"]
        )
        lines.append(
            f"| {arm} | {summary['success']}/{summary['total']} | "
            f"{summary['success_rate']:.1%} | "
            f"{summary['valid_but_wrong']} | {summary['invalid']} | "
            f"{rejection_errors} | {summary['failed']} | "
            f"{summary['call_count']} | {summary['total_tokens']} | "
            f"{_format_cost(summary)} |"
        )

    lines.extend(
        [
            "",
            "## By task family",
            "",
            "| arm | family | semantic success | rate | status |",
            "| --- | --- | ---: | ---: | --- |",
        ]
    )
    for arm in arms:
        for family, summary in summaries[arm]["by_family"].items():
            lines.append(
                f"| {arm} | {family} | "
                f"{summary['success']}/{summary['total']} | "
                f"{summary['success_rate']:.1%} | "
                f"{json.dumps(summary['status'], sort_keys=True)} |"
            )

    lines.extend(
        [
            "",
            "## Recovery",
            "",
            (
                "| arm | tasks with corrections | successful after correction | "
                "tool errors | recovered tool calls | tool recovery rate |"
            ),
            "| --- | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for arm in arms:
        summary = summaries[arm]
        lines.append(
            f"| {arm} | {summary['correction_runs']} | "
            f"{summary['correction_success_runs']} | "
            f"{summary['tool_error_runs']} | "
            f"{summary['tool_error_recovered_runs']} | "
            f"{_format_rate(summary['tool_error_recovery_rate'])} |"
        )
    lines.extend(
        [
            "",
            "## Provenance",
            "",
            f"- Prompt version: `{manifest['prompt_version']}`.",
            f"- Task-set SHA-256: `{manifest['task_set_sha256']}`.",
            f"- Network retries per call: {manifest['network_retries']}.",
            (
                f"- Maximum semantic corrections: "
                f"{manifest['max_semantic_corrections']}."
            ),
            (
                "- Raw prompts and responses are in `results.json`; one call per "
                "line is also available in `model_calls.jsonl`."
            ),
            (
                "- The model context never contains the task oracle, expected "
                "SMILES, or hidden operation arguments."
            ),
            (
                "- A missing cash value means the endpoint did not provide a "
                "known per-token price; token usage is still recorded."
            ),
            "",
        ]
    )
    return "\n".join(lines)


def replay_results(
    *,
    input_path: Path,
    tasks: list[Task],
    output: Path,
    model_name: str,
) -> dict[str, Any]:
    source = json.loads(input_path.read_text(encoding="utf-8"))
    task_by_id = {task.task_id: task for task in tasks}
    replayed: list[ModelRunRecord] = []
    for raw in source.get("runs", []):
        task = task_by_id.get(str(raw["task_id"]))
        if task is None:
            raise ValueError(f"replay task is missing from task file: {raw['task_id']}")
        submission = Submission.model_validate(raw["submission"])
        evaluation = evaluate_submission(
            task,
            submission,
            baseline=f"{model_name}:{raw['arm']}:replay",
        )
        replayed.append(
            ModelRunRecord(
                task_id=raw["task_id"],
                family=raw["family"],
                model=raw["model"],
                arm=raw["arm"],
                seed=raw["seed"],
                submission=submission,
                evaluation=evaluation,
                calls=[ModelCallTrace.model_validate(value) for value in raw["calls"]],
                tool_traces=[
                    ToolTrace.model_validate(value) for value in raw["tool_traces"]
                ],
                metadata=raw.get("metadata") or {},
            )
        )
    arms = list(
        dict.fromkeys(
            record.arm for record in sorted(replayed, key=lambda item: item.arm)
        )
    )
    payload = _build_payload(
        tasks=tasks,
        records=replayed,
        client=_NamedModel(model_name),
        arms=arms,
        started_at=str(source.get("started_at") or ""),
        seed=int(source.get("manifest", {}).get("seed", 0)),
        max_tokens=int(source.get("manifest", {}).get("max_tokens", 1200)),
        max_semantic_corrections=int(
            source.get("manifest", {}).get("max_semantic_corrections", 2)
        ),
        workers=int(source.get("manifest", {}).get("workers", 1)),
        replay=True,
    )
    payload["replayed_from"] = str(input_path.resolve())
    write_model_outputs(output, payload)
    return payload


class _NamedModel:
    def __init__(self, model: str):
        self.model = model
