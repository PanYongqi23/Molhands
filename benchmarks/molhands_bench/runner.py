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

from .coverage import (
    DEFAULT_COVERAGE_LOCK_PATH,
    DEFAULT_COVERAGE_TASK_PATH,
    verify_coverage_tasks,
    write_coverage_matrix,
    write_coverage_tasks,
)
from .fusion_generalization import (
    DEFAULT_FUSION_GENERALIZATION_LOCK_PATH,
    DEFAULT_FUSION_GENERALIZATION_TASK_PATH,
    verify_fusion_generalization_tasks,
    write_fusion_generalization_tasks,
)
from .holdout import (
    verify_test_tasks,
    write_test_tasks,
)
from .local_env import load_local_model_env
from .model_client import CostBudget, OpenAICompatibleModelClient
from .model_experiment import (
    aggregate_model_suite,
    merge_infrastructure_retries,
    replay_results,
    run_model_experiment,
    select_stratified_tasks,
    task_set_sha256,
    write_model_suite,
)
from .models import EvaluationResult, Submission, Task
from .multistep import (
    DEFAULT_MULTISTEP_LOCK_PATH,
    DEFAULT_MULTISTEP_TASK_PATH,
    execute_multistep_task,
    verify_multistep_tasks,
    write_multistep_tasks,
)
from .oracles import evaluate_submission
from .ring_fusion import (
    DEFAULT_RING_FUSION_LOCK_PATH,
    DEFAULT_RING_FUSION_TASK_PATH,
    verify_ring_fusion_tasks,
    write_ring_fusion_tasks,
)
from .robustness import (
    DEFAULT_ROBUSTNESS_LOCK_PATH,
    DEFAULT_ROBUSTNESS_TASK_PATH,
    verify_robustness_tasks,
    write_robustness_tasks,
)
from .stereochemistry import (
    DEFAULT_STEREO_LOCK_PATH,
    DEFAULT_STEREO_TASK_PATH,
    verify_stereo_tasks,
    write_stereo_tasks,
)
from .tasks import (
    DEFAULT_TASK_PATH,
    DEFAULT_TEST_LOCK_PATH,
    DEFAULT_TEST_TASK_PATH,
    generate_dev_tasks,
    load_tasks,
    write_dev_tasks,
)

CANDIDATE_OPERATIONS = {
    "mutate_atom",
    "change_bond",
    "replace_substructure",
    "fuse_candidate_with_template",
    "invert_atom_stereocenter",
    "set_atom_stereocenter",
    "clear_atom_stereocenter",
}


def _load_model_profiles(path: Path) -> tuple[str, str, list[dict[str, Any]]]:
    load_local_model_env()
    payload = json.loads(path.read_text(encoding="utf-8"))
    base_url_env = str(payload.get("base_url_env") or "").strip()
    base_url = str(
        payload.get("base_url")
        or (os.getenv(base_url_env) if base_url_env else "")
        or ""
    ).rstrip("/")
    api_key_env = str(payload.get("api_key_env") or "PARATERA_API_KEY")
    models = payload.get("models")
    if not base_url:
        raise ValueError(
            "model profile file must define base_url or a populated base_url_env"
        )
    if not isinstance(models, list) or not models:
        raise ValueError("model profile file must define a non-empty models list")
    normalized = []
    names = set()
    for item in models:
        if not isinstance(item, dict) or not str(item.get("model") or "").strip():
            raise ValueError("each model profile must define model")
        name = str(item["model"]).strip()
        if name in names:
            raise ValueError(f"duplicate model profile: {name}")
        names.add(name)
        normalized.append(
            {
                "model": name,
                "extra_body": dict(item.get("extra_body") or {}),
                "send_seed": bool(item.get("send_seed", True)),
                "input_cost_per_million": item.get("input_cost_per_million"),
                "output_cost_per_million": item.get("output_cost_per_million"),
            }
        )
    return base_url, api_key_env, normalized


def _parent_submission(task: Task) -> Submission:
    structures = [task.parent_smiles[0]] if task.parent_smiles else ["C"]
    return Submission(outcome="structure", structures=structures)


def _oracle_submission(task: Task) -> Submission:
    if task.oracle.kind == "reject":
        fragments = task.oracle.expected_error_contains
        if task.oracle.expected_error_any_contains:
            fragments = [*fragments, task.oracle.expected_error_any_contains[0]]
        return Submission(
            outcome="rejected",
            error_type=(
                task.oracle.expected_error_types[0]
                if task.oracle.expected_error_types
                else "InvalidStructureError"
            ),
            message=" ".join(fragments),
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
        if task.steps:
            final = execute_multistep_task(task, editor, parents[0])
            return Submission(
                outcome="structure",
                structures=[final.canonical_smiles],
                metadata={
                    "candidate_id": final.candidate_id,
                    "step_count": len(task.steps),
                },
            )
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
            "The oracle and direct-operation baselines validate that every",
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

    generate_test = subparsers.add_parser(
        "generate-test",
        help="generate and freeze the real-molecule held-out split",
    )
    generate_test.add_argument("--output", type=Path, default=DEFAULT_TEST_TASK_PATH)
    generate_test.add_argument(
        "--lock",
        type=Path,
        default=DEFAULT_TEST_LOCK_PATH,
    )
    generate_test.add_argument("--force", action="store_true")

    audit = subparsers.add_parser("audit", help="audit a benchmark task split")
    audit.add_argument("--tasks", type=Path, default=DEFAULT_TEST_TASK_PATH)
    audit.add_argument("--lock", type=Path, default=DEFAULT_TEST_LOCK_PATH)

    generate_fusion = subparsers.add_parser(
        "generate-fusion-test",
        help="generate and freeze the ring-fusion holdout",
    )
    generate_fusion.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_RING_FUSION_TASK_PATH,
    )
    generate_fusion.add_argument(
        "--lock",
        type=Path,
        default=DEFAULT_RING_FUSION_LOCK_PATH,
    )
    generate_fusion.add_argument("--force", action="store_true")

    audit_fusion = subparsers.add_parser(
        "audit-fusion",
        help="audit the frozen ring-fusion holdout",
    )
    audit_fusion.add_argument(
        "--tasks",
        type=Path,
        default=DEFAULT_RING_FUSION_TASK_PATH,
    )
    audit_fusion.add_argument(
        "--lock",
        type=Path,
        default=DEFAULT_RING_FUSION_LOCK_PATH,
    )

    generate_fusion_generalization = subparsers.add_parser(
        "generate-fusion-generalization",
        help="generate and freeze the fused-ring generalization suite",
    )
    generate_fusion_generalization.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_FUSION_GENERALIZATION_TASK_PATH,
    )
    generate_fusion_generalization.add_argument(
        "--lock",
        type=Path,
        default=DEFAULT_FUSION_GENERALIZATION_LOCK_PATH,
    )
    generate_fusion_generalization.add_argument(
        "--force",
        action="store_true",
    )

    audit_fusion_generalization = subparsers.add_parser(
        "audit-fusion-generalization",
        help="audit the frozen fused-ring generalization suite",
    )
    audit_fusion_generalization.add_argument(
        "--tasks",
        type=Path,
        default=DEFAULT_FUSION_GENERALIZATION_TASK_PATH,
    )
    audit_fusion_generalization.add_argument(
        "--lock",
        type=Path,
        default=DEFAULT_FUSION_GENERALIZATION_LOCK_PATH,
    )

    generate_multistep = subparsers.add_parser(
        "generate-multistep",
        help="generate and freeze the core multistep edit set",
    )
    generate_multistep.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_MULTISTEP_TASK_PATH,
    )
    generate_multistep.add_argument(
        "--lock",
        type=Path,
        default=DEFAULT_MULTISTEP_LOCK_PATH,
    )
    generate_multistep.add_argument("--force", action="store_true")

    audit_multistep = subparsers.add_parser(
        "audit-multistep",
        help="audit the frozen core multistep edit set",
    )
    audit_multistep.add_argument(
        "--tasks",
        type=Path,
        default=DEFAULT_MULTISTEP_TASK_PATH,
    )
    audit_multistep.add_argument(
        "--lock",
        type=Path,
        default=DEFAULT_MULTISTEP_LOCK_PATH,
    )

    generate_stereo = subparsers.add_parser(
        "generate-stereo-test",
        help="generate and freeze the tetrahedral stereochemistry holdout",
    )
    generate_stereo.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_STEREO_TASK_PATH,
    )
    generate_stereo.add_argument(
        "--lock",
        type=Path,
        default=DEFAULT_STEREO_LOCK_PATH,
    )
    generate_stereo.add_argument("--force", action="store_true")

    audit_stereo = subparsers.add_parser(
        "audit-stereo",
        help="audit the frozen tetrahedral stereochemistry holdout",
    )
    audit_stereo.add_argument(
        "--tasks",
        type=Path,
        default=DEFAULT_STEREO_TASK_PATH,
    )
    audit_stereo.add_argument(
        "--lock",
        type=Path,
        default=DEFAULT_STEREO_LOCK_PATH,
    )

    generate_coverage = subparsers.add_parser(
        "generate-coverage",
        help="build the unified all-family hidden coverage matrix",
    )
    generate_coverage.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_COVERAGE_TASK_PATH,
    )
    generate_coverage.add_argument(
        "--lock",
        type=Path,
        default=DEFAULT_COVERAGE_LOCK_PATH,
    )
    generate_coverage.add_argument("--force", action="store_true")

    audit_coverage = subparsers.add_parser(
        "audit-coverage",
        help="audit the unified all-family hidden coverage matrix",
    )
    audit_coverage.add_argument(
        "--tasks",
        type=Path,
        default=DEFAULT_COVERAGE_TASK_PATH,
    )
    audit_coverage.add_argument(
        "--lock",
        type=Path,
        default=DEFAULT_COVERAGE_LOCK_PATH,
    )

    generate_robustness = subparsers.add_parser(
        "generate-robustness",
        help="build frozen paraphrase and atom-index perturbation variants",
    )
    generate_robustness.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_ROBUSTNESS_TASK_PATH,
    )
    generate_robustness.add_argument(
        "--lock",
        type=Path,
        default=DEFAULT_ROBUSTNESS_LOCK_PATH,
    )
    generate_robustness.add_argument("--force", action="store_true")

    audit_robustness = subparsers.add_parser(
        "audit-robustness",
        help="audit the frozen paraphrase and atom-index perturbation variants",
    )
    audit_robustness.add_argument(
        "--tasks",
        type=Path,
        default=DEFAULT_ROBUSTNESS_TASK_PATH,
    )
    audit_robustness.add_argument(
        "--lock",
        type=Path,
        default=DEFAULT_ROBUSTNESS_LOCK_PATH,
    )

    coverage_report = subparsers.add_parser(
        "write-coverage-report",
        help="verify completed model runs and write the all-feature matrix",
    )
    coverage_report.add_argument(
        "--run",
        type=Path,
        action="append",
        required=True,
        help="results.json for one model; repeat for every evaluated model",
    )
    coverage_report.add_argument("--output", type=Path, required=True)
    coverage_report.add_argument(
        "--tasks",
        type=Path,
        default=DEFAULT_COVERAGE_TASK_PATH,
    )
    coverage_report.add_argument(
        "--lock",
        type=Path,
        default=DEFAULT_COVERAGE_LOCK_PATH,
    )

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
        "--task-id",
        action="append",
        default=[],
        help="run only the named task; repeat for multiple tasks",
    )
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
        "--wire-api",
        choices=("chat_completions", "responses"),
        default="chat_completions",
    )
    model_run.add_argument(
        "--extra-body-json",
        help="JSON object merged into the chat-completions request body",
    )
    model_run.add_argument("--no-seed", action="store_true")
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
    model_run.add_argument(
        "--budget-cny",
        type=float,
        help="hard model-spend ceiling in CNY; requires known token prices",
    )
    model_run.add_argument("--output", type=Path)

    model_suite = subparsers.add_parser(
        "model-suite",
        help="run a paired multi-model, multi-seed holdout experiment",
    )
    model_suite.add_argument(
        "--tasks",
        type=Path,
        default=DEFAULT_TEST_TASK_PATH,
    )
    model_suite.add_argument(
        "--models",
        default="",
    )
    model_suite.add_argument(
        "--profile-file",
        type=Path,
        help="JSON model profiles with endpoint, API-key env, and extra body",
    )
    model_suite.add_argument(
        "--arms",
        default="freeform,checked,rdkit_code,rdkit_mcp,molhands",
    )
    model_suite.add_argument("--seeds", default="0,1,2")
    model_suite.add_argument("--base-url")
    model_suite.add_argument("--api-key-env", default="OPENAI_API_KEY")
    model_suite.add_argument(
        "--wire-api",
        choices=("chat_completions", "responses"),
        default="chat_completions",
    )
    model_suite.add_argument("--limit", type=int, default=0)
    model_suite.add_argument("--max-tokens", type=int, default=1200)
    model_suite.add_argument("--max-semantic-corrections", type=int, default=2)
    model_suite.add_argument("--workers", type=int, default=4)
    model_suite.add_argument("--input-cost-per-million", type=float)
    model_suite.add_argument("--output-cost-per-million", type=float)
    model_suite.add_argument(
        "--budget-cny",
        type=float,
        help="hard model-spend ceiling in CNY shared by the entire suite",
    )
    model_suite.add_argument("--output", type=Path)
    model_suite.add_argument(
        "--reuse-existing",
        action="store_true",
        help="reuse compatible completed model/seed result files",
    )

    replay = subparsers.add_parser(
        "replay",
        help="re-score saved model submissions without calling the API",
    )
    replay.add_argument("--input", type=Path, required=True)
    replay.add_argument("--tasks", type=Path, default=DEFAULT_TASK_PATH)
    replay.add_argument("--output", type=Path, required=True)

    merge_retries = subparsers.add_parser(
        "merge-model-retries",
        help="replace infrastructure-failed cells with targeted retries",
    )
    merge_retries.add_argument("--base", type=Path, required=True)
    merge_retries.add_argument(
        "--retry",
        type=Path,
        action="append",
        required=True,
    )
    merge_retries.add_argument("--output", type=Path, required=True)
    return parser


def main() -> None:
    args = _parser().parse_args()
    if args.command == "generate":
        tasks = generate_dev_tasks()
        path = write_dev_tasks(args.output)
        print(f"Wrote {len(tasks)} tasks to {path}")
        return

    if args.command == "generate-test":
        lock = write_test_tasks(
            args.output,
            lock_path=args.lock,
            force=args.force,
        )
        print(json.dumps(lock, ensure_ascii=False, indent=2))
        return

    if args.command == "audit":
        audit = verify_test_tasks(args.tasks, lock_path=args.lock)
        print(json.dumps(audit, ensure_ascii=False, indent=2))
        return

    if args.command == "generate-fusion-test":
        lock = write_ring_fusion_tasks(
            args.output,
            lock_path=args.lock,
            force=args.force,
        )
        print(json.dumps(lock, ensure_ascii=False, indent=2))
        return

    if args.command == "audit-fusion":
        audit = verify_ring_fusion_tasks(args.tasks, lock_path=args.lock)
        print(json.dumps(audit, ensure_ascii=False, indent=2))
        return

    if args.command == "generate-fusion-generalization":
        lock = write_fusion_generalization_tasks(
            args.output,
            lock_path=args.lock,
            force=args.force,
        )
        print(json.dumps(lock, ensure_ascii=False, indent=2))
        return

    if args.command == "audit-fusion-generalization":
        audit = verify_fusion_generalization_tasks(
            args.tasks,
            lock_path=args.lock,
        )
        print(json.dumps(audit, ensure_ascii=False, indent=2))
        return

    if args.command == "generate-multistep":
        lock = write_multistep_tasks(
            args.output,
            lock_path=args.lock,
            force=args.force,
        )
        print(json.dumps(lock, ensure_ascii=False, indent=2))
        return

    if args.command == "audit-multistep":
        audit = verify_multistep_tasks(args.tasks, lock_path=args.lock)
        print(json.dumps(audit, ensure_ascii=False, indent=2))
        return

    if args.command == "generate-stereo-test":
        lock = write_stereo_tasks(
            args.output,
            lock_path=args.lock,
            force=args.force,
        )
        print(json.dumps(lock, ensure_ascii=False, indent=2))
        return

    if args.command == "audit-stereo":
        audit = verify_stereo_tasks(args.tasks, lock_path=args.lock)
        print(json.dumps(audit, ensure_ascii=False, indent=2))
        return

    if args.command == "generate-coverage":
        lock = write_coverage_tasks(
            args.output,
            lock_path=args.lock,
            force=args.force,
        )
        print(json.dumps(lock, ensure_ascii=False, indent=2))
        return

    if args.command == "audit-coverage":
        audit = verify_coverage_tasks(args.tasks, lock_path=args.lock)
        print(json.dumps(audit, ensure_ascii=False, indent=2))
        return

    if args.command == "generate-robustness":
        lock = write_robustness_tasks(
            args.output,
            lock_path=args.lock,
            force=args.force,
        )
        print(json.dumps(lock, ensure_ascii=False, indent=2))
        return

    if args.command == "audit-robustness":
        audit = verify_robustness_tasks(args.tasks, lock_path=args.lock)
        print(json.dumps(audit, ensure_ascii=False, indent=2))
        return

    if args.command == "write-coverage-report":
        report = write_coverage_matrix(
            args.run,
            args.output,
            task_path=args.tasks,
            lock_path=args.lock,
        )
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return

    if args.command == "model-run":
        tasks = load_tasks(args.tasks)
        if args.task_id:
            selected_ids = set(args.task_id)
            tasks = [task for task in tasks if task.task_id in selected_ids]
            missing = selected_ids - {task.task_id for task in tasks}
            if missing:
                raise ValueError(
                    "unknown task IDs: " + ", ".join(sorted(missing))
                )
        selected_tasks = select_stratified_tasks(tasks, args.limit)
        arms = [value.strip() for value in args.arms.split(",") if value.strip()]
        budget = CostBudget(args.budget_cny)
        client = OpenAICompatibleModelClient(
            model=args.model,
            base_url=args.base_url,
            api_key_env=args.api_key_env,
            input_cost_per_million=args.input_cost_per_million,
            output_cost_per_million=args.output_cost_per_million,
            extra_body=(
                json.loads(args.extra_body_json)
                if args.extra_body_json
                else None
            ),
            send_seed=not args.no_seed,
            wire_api=args.wire_api,
            budget=budget,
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
        print(f"MODEL_SPEND_CNY={budget.spent_cny:.6f}")
        print(output)
        return

    if args.command == "model-suite":
        tasks = load_tasks(args.tasks)
        selected_tasks = select_stratified_tasks(tasks, args.limit)
        if args.profile_file:
            base_url, api_key_env, profiles = _load_model_profiles(
                args.profile_file
            )
        else:
            base_url = args.base_url
            api_key_env = args.api_key_env
            profiles = [
                {
                    "model": value.strip(),
                    "extra_body": {},
                    "send_seed": True,
                    "input_cost_per_million": None,
                    "output_cost_per_million": None,
                }
                for value in args.models.split(",")
                if value.strip()
            ]
        requested_models = [
            value.strip() for value in args.models.split(",") if value.strip()
        ]
        if requested_models:
            requested = set(requested_models)
            profiles = [
                profile
                for profile in profiles
                if profile["model"] in requested
            ]
            available = {
                str(profile["model"])
                for profile in profiles
            }
            missing = sorted(requested - available)
            if missing:
                raise ValueError(
                    "requested models are not present in the profile: "
                    + ", ".join(missing)
                )
        models = [profile["model"] for profile in profiles]
        seeds = [int(value.strip()) for value in args.seeds.split(",") if value.strip()]
        arms = [value.strip() for value in args.arms.split(",") if value.strip()]
        if not models or not seeds or not arms:
            raise ValueError("models, seeds, and arms must all be non-empty")
        stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
        output = args.output or (
            Path(__file__).resolve().parents[1]
            / "results"
            / "model_suites"
            / f"{stamp}-holdout"
        )
        run_payloads = []
        budget = CostBudget(args.budget_cny)
        for profile in profiles:
            model = str(profile["model"])
            client = OpenAICompatibleModelClient(
                model=model,
                base_url=base_url,
                api_key_env=api_key_env,
                input_cost_per_million=(
                    args.input_cost_per_million
                    if args.input_cost_per_million is not None
                    else profile["input_cost_per_million"]
                ),
                output_cost_per_million=(
                    args.output_cost_per_million
                    if args.output_cost_per_million is not None
                    else profile["output_cost_per_million"]
                ),
                extra_body=profile["extra_body"],
                send_seed=bool(profile["send_seed"]),
                wire_api=args.wire_api,
                budget=budget,
            )
            safe_model = "".join(
                character if character.isalnum() or character in {"-", "_"} else "_"
                for character in model
            )
            for seed in seeds:
                print(f"SUITE model={model} seed={seed}", flush=True)

                def progress(
                    index,
                    total,
                    task,
                    arm,
                    evaluation,
                    *,
                    model=model,
                    seed=seed,
                ) -> None:
                    state = (
                        "success"
                        if evaluation.semantic_success
                        else evaluation.status
                    )
                    print(
                        f"[{model}/{seed} {index}/{total}] "
                        f"{task.task_id} {arm}: {state}",
                        flush=True,
                    )

                run_output = output / safe_model / f"seed-{seed}"
                existing_path = run_output / "results.json"
                if args.reuse_existing and existing_path.exists():
                    existing = json.loads(
                        existing_path.read_text(encoding="utf-8")
                    )
                    manifest = existing.get("manifest", {})
                    if (
                        manifest.get("model") == model
                        and int(manifest.get("seed", -1)) == seed
                        and manifest.get("arms") == arms
                        and int(manifest.get("task_count", -1)) == len(selected_tasks)
                        and manifest.get("task_set_sha256")
                        == task_set_sha256(selected_tasks)
                    ):
                        print(
                            f"REUSE model={model} seed={seed} "
                            f"{existing_path}",
                            flush=True,
                        )
                        run_payloads.append(existing)
                        continue
                run_payloads.append(
                    run_model_experiment(
                        selected_tasks,
                        client=client,
                        arms=arms,
                        output=run_output,
                        seed=seed,
                        max_tokens=args.max_tokens,
                        max_semantic_corrections=args.max_semantic_corrections,
                        workers=max(1, args.workers),
                        progress=progress,
                    )
                )
        aggregate = aggregate_model_suite(
            run_payloads,
            tasks=selected_tasks,
            models=models,
            seeds=seeds,
            arms=arms,
            model_costs={
                str(profile["model"]): (
                    profile["input_cost_per_million"],
                    profile["output_cost_per_million"],
                )
                for profile in profiles
            },
        )
        write_model_suite(output, aggregate)
        print(f"MODEL_SPEND_CNY={budget.spent_cny:.6f}")
        print(json.dumps(aggregate, ensure_ascii=False, indent=2))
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

    if args.command == "merge-model-retries":
        base_payload = json.loads(args.base.read_text(encoding="utf-8"))
        retry_payloads = [
            json.loads(path.read_text(encoding="utf-8"))
            for path in args.retry
        ]
        result = merge_infrastructure_retries(
            base_payload,
            retry_payloads,
            output=args.output,
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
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
