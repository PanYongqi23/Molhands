"""Run deterministic MolHands benchmark baselines and write reports."""

from __future__ import annotations

import argparse
import json
import os
import tempfile
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from rdkit import rdBase

from molhands import MolHands
from molhands.errors import MolHandsError

from .model_client import OpenAICompatibleModelClient
from .model_experiment import (
    replay_results,
    run_model_experiment,
    select_stratified_tasks,
)
from .models import EvaluationResult, Submission, Task
from .oracles import evaluate_submission
from .tasks import DEFAULT_TASK_PATH, generate_dev_tasks, load_tasks, write_dev_tasks

CANDIDATE_OPERATIONS = {
    "mutate_atom",
    "change_bond",
    "replace_substructure",
    "fuse_candidate_with_template",
}


def _parent_submission(task: Task) -> Submission:
    structures = [task.parent_smiles[0]] if task.parent_smiles else ["C"]
    return Submission(outcome="structure", structures=structures)


def _oracle_submission(task: Task) -> Submission:
    if task.oracle.kind == "reject":
        return Submission(
            outcome="rejected",
            error_type=task.oracle.expected_error_types[0],
            message=" ".join(task.oracle.expected_error_contains),
        )
    return Submission(outcome="structure", structures=task.oracle.expected_smiles)


def _shuffled_submission(
    task: Task,
    structure_tasks: list[Task],
    index: int,
) -> Submission:
    if task.oracle.kind == "reject":
        return _parent_submission(task)
    next_task = structure_tasks[(index + 1) % len(structure_tasks)]
    return Submission(outcome="structure", structures=next_task.oracle.expected_smiles[:1])


def _invalid_submission() -> Submission:
    return Submission(outcome="structure", structures=["not-a-smiles"])


def _direct_molhands_submission(task: Task) -> Submission:
    with tempfile.TemporaryDirectory(prefix=f"molhands-bench-{task.task_id}-") as workdir:
        editor = MolHands(
            profile="general",
            state_dir=Path(workdir),
            enforce_profile=False,
        )
        parents = [
            editor.register_reference(smiles, label=f"benchmark:parent:{index}")
            for index, smiles in enumerate(task.parent_smiles)
        ]
        arguments = dict(task.operation_arguments)
        if task.operation in CANDIDATE_OPERATIONS:
            arguments["candidate_id"] = parents[0].candidate_id
        try:
            result = getattr(editor, task.operation)(**arguments)
        except MolHandsError as exc:
            return Submission(
                outcome="rejected",
                error_type=type(exc).__name__,
                message=str(exc),
            )
    candidates = result if isinstance(result, list) else [result]
    return Submission(
        outcome="structure",
        structures=[candidate.canonical_smiles for candidate in candidates],
    )


def run_baseline(tasks: list[Task], baseline: str) -> list[EvaluationResult]:
    structure_tasks = [
        task for task in tasks if task.oracle.kind != "reject"
    ]
    structure_index = {
        task.task_id: index for index, task in enumerate(structure_tasks)
    }
    results = []
    for task in tasks:
        if baseline == "parent":
            submission = _parent_submission(task)
        elif baseline == "oracle":
            submission = _oracle_submission(task)
        elif baseline == "shuffled":
            submission = _shuffled_submission(
                task,
                structure_tasks,
                structure_index.get(task.task_id, 0),
            )
        elif baseline == "invalid":
            submission = _invalid_submission()
        elif baseline == "molhands_direct":
            submission = _direct_molhands_submission(task)
        else:
            raise ValueError(f"unknown baseline: {baseline}")
        if baseline == "invalid":
            with rdBase.BlockLogs():
                result = evaluate_submission(task, submission, baseline=baseline)
        else:
            result = evaluate_submission(task, submission, baseline=baseline)
        results.append(result)
    return results


def summarize(results: list[EvaluationResult]) -> dict[str, Any]:
    families = sorted({result.family for result in results})
    status = Counter(result.status for result in results)
    by_family = {}
    for family in families:
        selected = [result for result in results if result.family == family]
        by_family[family] = {
            "total": len(selected),
            "success": sum(result.semantic_success for result in selected),
            "status": dict(Counter(result.status for result in selected)),
        }
    return {
        "total": len(results),
        "success": sum(result.semantic_success for result in results),
        "success_rate": (
            sum(result.semantic_success for result in results) / len(results)
            if results
            else 0.0
        ),
        "status": dict(status),
        "by_family": by_family,
    }


def run_all_baselines(
    tasks: list[Task],
    *,
    baselines: list[str] | None = None,
) -> dict[str, Any]:
    selected_baselines = baselines or [
        "parent",
        "oracle",
        "shuffled",
        "invalid",
        "molhands_direct",
    ]
    runs = []
    summaries = {}
    for baseline in selected_baselines:
        results = run_baseline(tasks, baseline)
        summaries[baseline] = summarize(results)
        runs.extend(result.model_dump(mode="json") for result in results)
    return {
        "schema_version": "molhands-edit-results.v1",
        "created_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "task_count": len(tasks),
        "baselines": selected_baselines,
        "summaries": summaries,
        "results": runs,
    }


def write_report(output: Path, payload: dict[str, Any]) -> None:
    output.mkdir(parents=True, exist_ok=True)
    (output / "results.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# MolHands benchmark baseline validation",
        "",
        f"Tasks: {payload['task_count']}",
        "",
        "| baseline | success | rate | valid but wrong | invalid | wrong rejection |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for baseline in payload["baselines"]:
        summary = payload["summaries"][baseline]
        status = summary["status"]
        lines.append(
            f"| {baseline} | {summary['success']}/{summary['total']} | "
            f"{summary['success_rate']:.1%} | "
            f"{status.get('valid_but_wrong', 0)} | "
            f"{status.get('invalid', 0)} | "
            f"{status.get('wrong_rejection', 0)} |"
        )
    lines.extend(
        [
            "",
            "The oracle and direct-operation baselines validate that every development",
            "task is executable and that its scoring rule accepts the intended result.",
            "The parent, shuffled, and invalid baselines provide negative controls.",
        ]
    )
    (output / "REPORT.md").write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8",
    )


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    generate = subparsers.add_parser("generate", help="generate the development split")
    generate.add_argument("--output", type=Path, default=DEFAULT_TASK_PATH)

    validate = subparsers.add_parser("run", help="run deterministic baselines")
    validate.add_argument("--tasks", type=Path, default=DEFAULT_TASK_PATH)
    validate.add_argument(
        "--baselines",
        default="parent,oracle,shuffled,invalid,molhands_direct",
        help="comma-separated baseline names",
    )
    validate.add_argument("--output", type=Path)

    model_run = subparsers.add_parser(
        "model-run",
        help="run paired freeform, checked, and MolHands model experiments",
    )
    model_run.add_argument("--tasks", type=Path, default=DEFAULT_TASK_PATH)
    model_run.add_argument(
        "--model",
        default=os.getenv("MOLHANDS_MODEL", "gpt-5.6-luna"),
    )
    model_run.add_argument(
        "--arms",
        default="freeform,checked,molhands",
        help="comma-separated model arms",
    )
    model_run.add_argument("--base-url")
    model_run.add_argument("--api-key-env", default="OPENAI_API_KEY")
    model_run.add_argument(
        "--limit",
        type=int,
        default=0,
        help="0 runs the full split; positive values select one task per family",
    )
    model_run.add_argument("--seed", type=int, default=0)
    model_run.add_argument("--max-tokens", type=int, default=1200)
    model_run.add_argument("--max-semantic-corrections", type=int, default=2)
    model_run.add_argument("--workers", type=int, default=1)
    model_run.add_argument("--input-cost-per-million", type=float)
    model_run.add_argument("--output-cost-per-million", type=float)
    model_run.add_argument("--output", type=Path)

    replay = subparsers.add_parser(
        "replay",
        help="re-score saved model submissions without calling the API",
    )
    replay.add_argument("--input", type=Path, required=True)
    replay.add_argument("--tasks", type=Path, default=DEFAULT_TASK_PATH)
    replay.add_argument("--output", type=Path, required=True)
    return parser


def main() -> None:
    args = _parser().parse_args()
    if args.command == "generate":
        tasks = generate_dev_tasks()
        path = write_dev_tasks(args.output)
        print(f"Wrote {len(tasks)} tasks to {path}")
        return

    if args.command == "model-run":
        tasks = load_tasks(args.tasks)
        selected_tasks = select_stratified_tasks(tasks, args.limit)
        arms = [value.strip() for value in args.arms.split(",") if value.strip()]
        client = OpenAICompatibleModelClient(
            model=args.model,
            base_url=args.base_url,
            api_key_env=args.api_key_env,
            input_cost_per_million=args.input_cost_per_million,
            output_cost_per_million=args.output_cost_per_million,
        )
        stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
        safe_model = "".join(
            character if character.isalnum() or character in {"-", "_"} else "_"
            for character in args.model
        )
        output = args.output or (
            Path(__file__).resolve().parents[1]
            / "results"
            / "model_runs"
            / f"{stamp}-{safe_model}"
        )

        def progress(index, total, task, arm, evaluation) -> None:
            state = "success" if evaluation.semantic_success else evaluation.status
            print(f"[{index}/{total}] {task.task_id} {arm}: {state}", flush=True)

        payload = run_model_experiment(
            selected_tasks,
            client=client,
            arms=arms,
            output=output,
            seed=args.seed,
            max_tokens=args.max_tokens,
            max_semantic_corrections=args.max_semantic_corrections,
            workers=max(1, args.workers),
            progress=progress,
        )
        print(json.dumps(payload["summaries"], ensure_ascii=False, indent=2))
        print(output)
        return

    if args.command == "replay":
        source = json.loads(args.input.read_text(encoding="utf-8"))
        model_name = str(
            source.get("manifest", {}).get("model", "unknown-model")
        )
        tasks = load_tasks(args.tasks)
        payload = replay_results(
            input_path=args.input,
            tasks=tasks,
            output=args.output,
            model_name=model_name,
        )
        print(json.dumps(payload["summaries"], ensure_ascii=False, indent=2))
        print(args.output)
        return

    tasks = load_tasks(args.tasks)
    baselines = [value.strip() for value in args.baselines.split(",") if value.strip()]
    payload = run_all_baselines(tasks, baselines=baselines)
    output = args.output or (
        Path(__file__).resolve().parents[1] / "results" / "dev_baselines"
    )
    write_report(output, payload)
    print(json.dumps(payload["summaries"], ensure_ascii=False, indent=2))
    print(output)


if __name__ == "__main__":
    main()
