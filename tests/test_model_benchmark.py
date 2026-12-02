from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from benchmarks.molhands_bench.adapters import (
    AdapterContext,
    CheckedSubmissionAdapter,
    FreeformSubmissionAdapter,
    MolHandsSubmissionAdapter,
    build_task_context,
)
from benchmarks.molhands_bench.model_client import ModelCompletion
from benchmarks.molhands_bench.model_experiment import (
    replay_results,
    run_model_experiment,
)
from benchmarks.molhands_bench.models import (
    ModelUsage,
    OracleSpec,
    Task,
)
from benchmarks.molhands_bench.tasks import DEFAULT_TASK_PATH, load_tasks


def _task(*, require_rejection: bool = False) -> Task:
    if require_rejection:
        return Task(
            task_id="reject-sentinel",
            family="reject",
            difficulty="easy",
            instruction="Try an invalid bond edit and report the failure.",
            parent_smiles=["c1ccccc1"],
            operation="change_bond",
            operation_arguments={
                "begin_atom_index": 0,
                "end_atom_index": 3,
                "order": "double",
            },
            oracle=OracleSpec(
                kind="reject",
                expected_error_types=["InvalidStructureError"],
                expected_error_contains=["not bonded"],
            ),
        )
    return Task(
        task_id="atom-sentinel",
        family="atom_edit",
        difficulty="easy",
        instruction="Change atom index 0 of benzene from carbon to nitrogen.",
        parent_smiles=["c1ccccc1"],
        operation="mutate_atom",
        operation_arguments={"atom_index": 918273, "new_element": "Xx"},
        oracle=OracleSpec(
            kind="exact",
            expected_smiles=["ORACLE_ONLY_SENTINEL"],
        ),
    )


class ScriptedClient:
    model = "scripted-model"

    def __init__(self, responses: Sequence[str]):
        self.responses = list(responses)
        self.requests: list[list[dict[str, str]]] = []

    def complete(
        self,
        messages: Sequence[Mapping[str, str]],
        *,
        max_tokens: int = 1200,
        temperature: float = 0.0,
        seed: int | None = None,
        response_format: Mapping[str, Any] | None = None,
    ) -> ModelCompletion:
        self.requests.append([dict(message) for message in messages])
        content = self.responses.pop(0)
        return ModelCompletion(
            response_id=f"scripted-{len(self.requests)}",
            content=content,
            usage=ModelUsage(input_tokens=10, output_tokens=5),
            latency_seconds=0.01,
            finish_reason="stop",
            estimated_cost=None,
            attempts=1,
        )


class ContextAwareActionClient(ScriptedClient):
    def complete(self, messages, **kwargs):
        if not self.requests:
            return super().complete(messages, **kwargs)
        context_message = next(
            message
            for message in messages
            if message.get("role") == "user"
            and str(message.get("content", "")).startswith("{")
        )
        context = json.loads(str(context_message["content"]))
        candidate_id = context["parents"][0]["candidate_id"]
        self.responses = [
            json.dumps(
                {
                    "action": "mutate_atom",
                    "arguments": {
                        "candidate_id": candidate_id,
                        "atom_index": 0,
                        "new_element": "N",
                    },
                }
            )
        ]
        return super().complete(messages, **kwargs)


class FixedActionClient(ScriptedClient):
    def complete(self, messages, **kwargs):
        context_message = next(
            message
            for message in messages
            if message.get("role") == "user"
            and str(message.get("content", "")).startswith("{")
        )
        context = json.loads(str(context_message["content"]))
        self.responses = [
            json.dumps(
                {
                    "action": "mutate_atom",
                    "arguments": {
                        "candidate_id": context["parents"][0]["candidate_id"],
                        "atom_index": 0,
                        "new_element": "N",
                    },
                }
            )
        ]
        return super().complete(messages, **kwargs)


def _context(client: ScriptedClient, tmp_path: Path) -> AdapterContext:
    return AdapterContext(client=client, state_dir=tmp_path, seed=17)


def test_model_context_excludes_oracle_and_hidden_operation_arguments(
    tmp_path: Path,
) -> None:
    task = _task()
    context, _editor, temporary = build_task_context(
        task,
        include_templates=True,
        include_operations=True,
    )
    serialized = json.dumps(context, sort_keys=True)
    try:
        assert "ORACLE_ONLY_SENTINEL" not in serialized
        assert "918273" not in serialized
        assert '"oracle"' not in serialized
        assert '"operation_arguments"' not in serialized
        assert "operations" in context
        assert context["parents"][0]["candidate_id"]
    finally:
        temporary.cleanup()


def test_freeform_adapter_returns_a_scored_structure(tmp_path: Path) -> None:
    client = ScriptedClient(
        [
            json.dumps(
                {
                    "outcome": "structure",
                    "smiles": "C1=CC=NC=C1",
                    "claimed_change": "C to N",
                }
            )
        ]
    )
    result = FreeformSubmissionAdapter().submit(_task(), _context(client, tmp_path))
    assert result.submission.outcome == "structure"
    assert result.metadata["semantic_corrections"] == 0
    assert len(result.calls) == 1


def test_checked_adapter_corrects_invalid_structure(tmp_path: Path) -> None:
    client = ScriptedClient(
        [
            json.dumps(
                {
                    "outcome": "structure",
                    "smiles": "not-a-smiles",
                    "claimed_change": "first attempt",
                }
            ),
            json.dumps(
                {
                    "outcome": "structure",
                    "smiles": "C1=CC=NC=C1",
                    "claimed_change": "corrected",
                }
            ),
        ]
    )
    result = CheckedSubmissionAdapter().submit(
        _task(),
        _context(client, tmp_path),
    )
    assert result.submission.outcome == "structure"
    assert result.metadata["semantic_corrections"] == 1
    assert result.metadata["feedback"]
    assert len(result.calls) == 2


def test_molhands_adapter_constructs_a_candidate(tmp_path: Path) -> None:
    task = _task()
    client = FixedActionClient([])
    result = MolHandsSubmissionAdapter().submit(
        task,
        _context(client, tmp_path),
    )
    assert result.submission.outcome == "structure"
    assert result.submission.structures == ["c1ccncc1"]
    assert result.tool_traces[0].candidate_ids
    assert result.tool_traces[0].status == "candidate"


def test_molhands_adapter_records_recovery_after_tool_error(
    tmp_path: Path,
) -> None:
    client = ContextAwareActionClient(
        [
            json.dumps(
                {
                    "action": "mutate_atom",
                    "arguments": {
                        "candidate_id": "missing-candidate",
                        "atom_index": 0,
                        "new_element": "N",
                    },
                }
            )
        ]
    )
    result = MolHandsSubmissionAdapter().submit(
        _task(),
        _context(client, tmp_path),
    )
    assert result.submission.structures == ["c1ccncc1"]
    assert result.metadata["recovered_from_tool_error"] is True
    assert result.tool_traces[0].status == "error"
    assert result.tool_traces[1].status == "candidate"


def test_replay_rescores_saved_submissions_without_model_calls(
    tmp_path: Path,
) -> None:
    task = _task()
    client = ScriptedClient(
        [
            json.dumps(
                {
                    "outcome": "structure",
                    "smiles": "C1=CC=NC=C1",
                    "claimed_change": "C to N",
                }
            )
        ]
    )
    first_output = tmp_path / "first"
    payload = run_model_experiment(
        [task],
        client=client,
        arms=["freeform"],
        output=first_output,
    )
    assert payload["summaries"]["freeform"]["success"] == 0
    assert len(client.requests) == 1

    replay_output = tmp_path / "replay"
    replay = replay_results(
        input_path=first_output / "results.json",
        tasks=[task],
        output=replay_output,
        model_name=client.model,
    )
    assert replay["replay"] is True
    assert replay["summaries"]["freeform"]["success"] == 0
    assert (replay_output / "REPORT.md").exists()
    assert (replay_output / "model_calls.jsonl").exists()


def test_stratified_smoke_selection_covers_distinct_families() -> None:
    from benchmarks.molhands_bench.model_experiment import select_stratified_tasks

    tasks = load_tasks(DEFAULT_TASK_PATH)
    selected = select_stratified_tasks(tasks, 5)
    assert len(selected) == 5
    assert len({task.family for task in selected}) == 5
