from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from benchmarks.molhands_bench.adapters import (
    AdapterContext,
    MolHandsSubmissionAdapter,
)
from benchmarks.molhands_bench.model_client import ModelCompletion
from benchmarks.molhands_bench.models import ModelUsage, Task
from benchmarks.molhands_bench.multistep import (
    DEFAULT_MULTISTEP_LOCK_PATH,
    DEFAULT_MULTISTEP_TASK_PATH,
    verify_multistep_tasks,
)
from benchmarks.molhands_bench.oracles import evaluate_submission
from benchmarks.molhands_bench.runner import run_baseline
from benchmarks.molhands_bench.tasks import load_tasks


class _MultistepClient:
    model = "scripted-multistep"

    def __init__(self, task: Task):
        self.task = task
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
        user = next(
            message
            for message in messages
            if message.get("role") == "user"
            and str(message.get("content", "")).startswith("{")
        )
        context = json.loads(str(user["content"]))
        step_index = int(context["progress"]["current_step"]) - 1
        step = self.task.steps[step_index]
        arguments = {
            **step.operation_arguments,
            "candidate_id": context["parents"][0]["candidate_id"],
        }
        return ModelCompletion(
            response_id=f"multistep-{len(self.requests)}",
            content=json.dumps(
                {
                    "action": step.operation,
                    "arguments": arguments,
                }
            ),
            usage=ModelUsage(input_tokens=20, output_tokens=10),
            latency_seconds=0.01,
            finish_reason="stop",
            estimated_cost=None,
            attempts=1,
        )


def test_multistep_split_is_frozen_and_directly_executable() -> None:
    audit = verify_multistep_tasks(
        DEFAULT_MULTISTEP_TASK_PATH,
        lock_path=DEFAULT_MULTISTEP_LOCK_PATH,
    )
    assert audit["tasks"] == 15
    assert audit["two_step"] == 11
    assert audit["three_step"] == 4
    assert "invert_atom_stereocenter" in audit["operations"]

    tasks = load_tasks(DEFAULT_MULTISTEP_TASK_PATH)
    assert all(2 <= len(task.steps) <= 3 for task in tasks)
    direct = run_baseline(tasks, "molhands_direct")
    parent = run_baseline(tasks, "parent")
    shuffled = run_baseline(tasks, "shuffled")
    assert all(result.semantic_success for result in direct)
    assert not any(result.semantic_success for result in parent)
    assert not any(result.semantic_success for result in shuffled)


def test_molhands_adapter_executes_each_step_with_the_previous_candidate(
    tmp_path: Path,
) -> None:
    task = next(
        task
        for task in load_tasks(DEFAULT_MULTISTEP_TASK_PATH)
        if task.task_id == "multistep-chiral-r-invert-then-chlorinate"
    )
    client = _MultistepClient(task)
    result = MolHandsSubmissionAdapter().submit(
        task,
        AdapterContext(
            client=client,
            state_dir=tmp_path,
            seed=0,
        ),
    )

    evaluation = evaluate_submission(
        task,
        result.submission,
        baseline="scripted-multistep",
    )
    assert evaluation.semantic_success is True
    assert len(result.calls) == len(task.steps)
    assert len(result.tool_traces) == len(task.steps)
    assert result.metadata["completed_steps"][0]["candidate_id"] != (
        result.metadata["completed_steps"][1]["candidate_id"]
    )
    assert result.metadata["completed_steps"][0]["action"] == (
        "invert_atom_stereocenter"
    )
