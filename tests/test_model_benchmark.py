from __future__ import annotations

import json
import os
import re
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from benchmarks.molhands_bench.adapters import (
    AdapterContext,
    CheckedSubmissionAdapter,
    FreeformSubmissionAdapter,
    MolHandsNoLineageSubmissionAdapter,
    MolHandsSubmissionAdapter,
    MolHandsUnguardedSubmissionAdapter,
    RDKitCodeSubmissionAdapter,
    RDKitMCPSubmissionAdapter,
    TypedToolsSubmissionAdapter,
    build_task_context,
)
from benchmarks.molhands_bench.code_runner import execute as execute_rdkit_code
from benchmarks.molhands_bench.fusion_generalization import (
    DEFAULT_FUSION_GENERALIZATION_LOCK_PATH,
    DEFAULT_FUSION_GENERALIZATION_TASK_PATH,
    verify_fusion_generalization_tasks,
)
from benchmarks.molhands_bench.holdout import verify_test_tasks
from benchmarks.molhands_bench.local_env import load_local_model_env
from benchmarks.molhands_bench.model_client import (
    BudgetExceededError,
    CostBudget,
    ModelCompletion,
    OpenAICompatibleModelClient,
)
from benchmarks.molhands_bench.model_experiment import (
    aggregate_model_suite,
    replay_results,
    run_model_experiment,
    task_set_sha256,
)
from benchmarks.molhands_bench.models import (
    ModelUsage,
    OracleSpec,
    Task,
)
from benchmarks.molhands_bench.oracles import evaluate_submission
from benchmarks.molhands_bench.ring_fusion import (
    DEFAULT_RING_FUSION_LOCK_PATH,
    DEFAULT_RING_FUSION_TASK_PATH,
    verify_ring_fusion_tasks,
)
from benchmarks.molhands_bench.runner import _load_model_profiles, run_baseline
from benchmarks.molhands_bench.tasks import (
    DEFAULT_TASK_PATH,
    DEFAULT_TEST_LOCK_PATH,
    DEFAULT_TEST_TASK_PATH,
    load_tasks,
)


class _FakeHTTPResponse:
    def __init__(self, payload: dict[str, Any]):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self) -> bytes:
        return json.dumps(self.payload).encode("utf-8")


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


class FixedCodeClient(ScriptedClient):
    def complete(self, messages, **kwargs):
        context_message = next(
            message
            for message in messages
            if message.get("role") == "user"
            and str(message.get("content", "")).startswith("{")
        )
        context = json.loads(str(context_message["content"]))
        parent = context["parents"][0]["canonical_smiles"]
        code = (
            "from rdkit import Chem\n"
            f"molecule = Chem.MolFromSmiles({parent!r})\n"
            "molecule.GetAtomWithIdx(0).SetAtomicNum(7)\n"
            "result_smiles = Chem.MolToSmiles(molecule)\n"
        )
        self.responses = [
            json.dumps({"code": code, "claimed_change": "C to N"})
        ]
        return super().complete(messages, **kwargs)


class FixedGenericToolClient(ScriptedClient):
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
                    "action": "rdkit_mutate_atom",
                    "arguments": {
                        "molecule_id": context["parents"][0]["molecule_id"],
                        "atom_index": 0,
                        "new_element": "N",
                    },
                }
            )
        ]
        return super().complete(messages, **kwargs)


class QwenStyleReplacementClient(ScriptedClient):
    """Replay Qwen's observed bracketed-fragment error, then use the feedback."""

    def __init__(self, task: Task):
        super().__init__([])
        match = re.search(
            r"匹配 (.+?) 的子结构替换为 (.+?)，保持",
            task.instruction,
        )
        assert match is not None
        self.old_smarts = match.group(1)
        self.replacement = match.group(2)

    def complete(self, messages, **kwargs):
        context_message = next(
            message
            for message in messages
            if message.get("role") == "user"
            and str(message.get("content", "")).startswith("{")
        )
        context = json.loads(str(context_message["content"]))
        feedback = "\n".join(
            str(message.get("content", ""))
            for message in messages
            if message.get("role") == "user"
            and not str(message.get("content", "")).startswith("{")
        )
        if "new_fragment_smiles=" in feedback and "ordinary unbracketed" in feedback:
            fragment = self.replacement
        elif self.replacement in {"F", "Cl"}:
            fragment = f"[{self.replacement}-]"
        else:
            fragment = f"[{self.replacement}]"
        self.responses = [
            json.dumps(
                {
                    "action": "replace_substructure",
                    "arguments": {
                        "candidate_id": context["parents"][0]["candidate_id"],
                        "old_smarts": self.old_smarts,
                        "new_fragment_smiles": fragment,
                        "replace_all": False,
                    },
                }
            )
        ]
        return super().complete(messages, **kwargs)


class ModelAuthoredSmilesClient(ScriptedClient):
    def __init__(self, smiles: str):
        super().__init__([])
        self.smiles = smiles

    def complete(self, messages, **kwargs):
        self.responses = [
            json.dumps(
                {
                    "action": "rdkit_apply_smiles",
                    "arguments": {"smiles": self.smiles},
                }
            )
        ]
        return super().complete(messages, **kwargs)


class UnguardedSmilesClient(ScriptedClient):
    def __init__(self, smiles: str):
        super().__init__([])
        self.smiles = smiles

    def complete(self, messages, **kwargs):
        self.responses = [
            json.dumps(
                {
                    "action": "submit_smiles",
                    "arguments": {"smiles": self.smiles},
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


def test_molhands_operation_contract_teaches_safe_replacement_arguments(
    tmp_path: Path,
) -> None:
    task = _task()
    client = FixedActionClient([])
    context, _editor, temporary = build_task_context(
        task,
        include_templates=False,
        include_operations=True,
    )
    try:
        replacement = context["operations"]["replace_substructure"]
        assert "unbracketed" in replacement["new_fragment_smiles"]
        assert "[N] is a radical" in replacement["new_fragment_smiles"]
        assert "*OC for methoxy" in replacement["new_fragment_smiles"]
        assert "fallback" in replacement["new_attachment_atom_index"]
        assert "unambiguous parent-side bond" in replacement[
            "old_attachment_atom_index"
        ]
        assert "default false" in replacement["replace_all"]
    finally:
        temporary.cleanup()

    result = MolHandsSubmissionAdapter().submit(
        _task(),
        _context(client, tmp_path),
    )
    system_message = result.calls[0].request_messages[0]["content"]
    assert "ordinary unbracketed SMILES symbol" in system_message
    assert "replace_all=false" in system_message
    assert "*OC for methoxy" in system_message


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


def test_molhands_no_lineage_uses_transient_aliases(tmp_path: Path) -> None:
    client = FixedActionClient([])
    result = MolHandsNoLineageSubmissionAdapter().submit(
        _task(),
        _context(client, tmp_path),
    )
    context_message = next(
        message
        for message in client.requests[0]
        if message.get("role") == "user"
        and str(message.get("content", "")).startswith("{")
    )
    context = json.loads(str(context_message["content"]))
    assert context["parents"][0]["candidate_id"] == "parent-0"
    assert result.submission.structures == ["c1ccncc1"]
    assert "candidate_id" not in result.submission.metadata


def test_capability_matched_typed_tools_use_neutral_prompt_and_aliases(
    tmp_path: Path,
) -> None:
    client = FixedActionClient([])
    result = TypedToolsSubmissionAdapter().submit(
        _task(),
        _context(client, tmp_path),
    )
    context_message = next(
        message
        for message in client.requests[0]
        if message.get("role") == "user"
        and str(message.get("content", "")).startswith("{")
    )
    context = json.loads(str(context_message["content"]))
    system_message = client.requests[0][0]["content"]
    assert context["parents"][0]["candidate_id"] == "parent-0"
    assert "capability-matched typed chemistry tools" in system_message
    assert "MolHands" not in system_message
    assert result.submission.structures == ["c1ccncc1"]
    assert result.calls[0].prompt_version.endswith("-typed-tools")
    assert "candidate_id" not in result.submission.metadata


def test_molhands_no_lineage_surfaces_unknown_alias_as_tool_error(
    tmp_path: Path,
) -> None:
    client = ScriptedClient(
        [
            json.dumps(
                {
                    "action": "mutate_atom",
                    "arguments": {
                        "candidate_id": "parent-0-1",
                        "atom_index": 0,
                        "new_element": "N",
                    },
                }
            )
        ]
    )
    result = MolHandsNoLineageSubmissionAdapter().submit(
        _task(),
        AdapterContext(
            client=client,
            state_dir=tmp_path,
            seed=17,
            max_semantic_corrections=0,
        ),
    )
    assert result.submission.outcome == "rejected"
    assert result.tool_traces[0].status == "error"


def test_molhands_unguarded_ablation_accepts_model_authored_smiles(
    tmp_path: Path,
) -> None:
    result = MolHandsUnguardedSubmissionAdapter().submit(
        _task(),
        _context(UnguardedSmilesClient("c1ccccc1"), tmp_path),
    )
    assert result.submission.outcome == "structure"
    assert result.submission.structures == ["c1ccccc1"]
    assert result.submission.metadata["guard_bypassed"] is True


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


def test_rdkit_code_adapter_executes_in_an_isolated_runner(
    tmp_path: Path,
) -> None:
    result = RDKitCodeSubmissionAdapter().submit(
        _task(),
        _context(FixedCodeClient([]), tmp_path),
    )
    assert result.submission.structures == ["c1ccncc1"]
    assert result.tool_traces[0].action == "rdkit_code"


def test_code_runner_blocks_non_rdkit_imports() -> None:
    result = execute_rdkit_code("import os\nresult_smiles = 'C'")
    assert result["ok"] is False
    assert result["error_type"] == "CodePolicyError"


def test_generic_rdkit_mcp_adapter_constructs_a_structure(
    tmp_path: Path,
) -> None:
    result = RDKitMCPSubmissionAdapter().submit(
        _task(),
        _context(FixedGenericToolClient([]), tmp_path),
    )
    assert result.submission.structures == ["c1ccncc1"]
    assert result.tool_traces[0].action == "rdkit_mutate_atom"
    assert result.tool_traces[0].candidate_ids == []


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


def test_gpt_profile_resolves_endpoint_without_storing_it(
    monkeypatch,
) -> None:
    monkeypatch.setenv("OPENAI_BASE_URL", "https://example.invalid/v1")
    profile = (
        Path(__file__).resolve().parents[1]
        / "benchmarks"
        / "gpt_model_profiles.json"
    )
    base_url, api_key_env, models = _load_model_profiles(profile)
    assert base_url == "https://example.invalid/v1"
    assert api_key_env == "OPENAI_API_KEY"
    assert {item["model"] for item in models} == {"gpt-5.5", "gpt-5.6-luna"}
    assert "example.invalid" not in profile.read_text(encoding="utf-8")


def test_heldout_real_molecule_split_is_frozen_and_covers_all_domains() -> None:
    audit = verify_test_tasks(
        DEFAULT_TEST_TASK_PATH,
        lock_path=DEFAULT_TEST_LOCK_PATH,
    )
    assert audit["task_count"] == 28
    assert set(audit["domains"]) == {
        "electrolyte",
        "lipid",
        "natural_product",
        "nfa",
        "peptide",
        "sugar",
        "tadf",
    }
    assert audit["max_heavy_atoms"] >= 100
    assert task_set_sha256(load_tasks(DEFAULT_TEST_TASK_PATH)) == (
        "07c63b56b36136289e21a8d8b61e69f76455199f695915a70a3d203ccf4d7cc8"
    )


def test_interface_fix_recovers_qwen_failure_mode_on_calibration_replacements(
    tmp_path: Path,
) -> None:
    calibration = (
        Path(__file__).resolve().parents[1]
        / "benchmarks"
        / "molhands_bench"
        / "data"
        / "calibration_real_molecules_20261202.jsonl"
    )
    tasks = [
        task
        for task in load_tasks(calibration)
        if task.family == "substructure_replace"
    ]
    assert len(tasks) == 7

    recovered = 0
    for index, task in enumerate(tasks):
        client = QwenStyleReplacementClient(task)
        result = MolHandsSubmissionAdapter().submit(
            task,
            _context(client, tmp_path / f"calibration-{index}"),
        )
        evaluation = evaluate_submission(
            task,
            result.submission,
            baseline="qwen-style-calibration",
        )
        assert evaluation.semantic_success is True
        assert result.metadata["semantic_corrections"] == 1
        assert result.tool_traces[0].status == "error"
        assert "ordinary unbracketed" in str(result.tool_traces[0].message)
        recovered += 1

    assert recovered == 7


def test_ring_fusion_holdout_is_frozen_and_directly_executable(
    tmp_path: Path,
) -> None:
    audit = verify_ring_fusion_tasks(
        DEFAULT_RING_FUSION_TASK_PATH,
        lock_path=DEFAULT_RING_FUSION_LOCK_PATH,
    )
    assert audit["task_count"] == 12
    assert audit["families"] == {"fused_ring": 12}
    assert audit["edge_kinds"] == {"c-c": 7, "c-n": 3, "n-n": 2}

    tasks = load_tasks(DEFAULT_RING_FUSION_TASK_PATH)
    direct = run_baseline(tasks, "molhands_direct")
    assert all(result.semantic_success for result in direct)

    for index, task in enumerate(tasks):
        client = ModelAuthoredSmilesClient(task.oracle.expected_smiles[0])
        result = RDKitMCPSubmissionAdapter().submit(
            task,
            _context(client, tmp_path / f"generic-fusion-{index}"),
        )
        evaluation = evaluate_submission(
            task,
            result.submission,
            baseline="generic-mcp-model-authored-smiles",
        )
        assert evaluation.semantic_success is True
        assert result.tool_traces[0].action == "rdkit_apply_smiles"


def test_fusion_generalization_suite_is_frozen_and_directly_executable() -> (
    None
):
    audit = verify_fusion_generalization_tasks(
        DEFAULT_FUSION_GENERALIZATION_TASK_PATH,
        lock_path=DEFAULT_FUSION_GENERALIZATION_LOCK_PATH,
    )
    assert audit["task_count"] == 18
    assert audit["unique_parents"] == 12
    assert audit["unique_templates"] == 11
    assert audit["edge_kinds"] == {"c-c": 5, "c-n": 10, "n-n": 3}

    tasks = load_tasks(DEFAULT_FUSION_GENERALIZATION_TASK_PATH)
    direct = run_baseline(tasks, "molhands_direct")
    assert all(result.semantic_success for result in direct)


def test_suite_aggregation_pools_seeds_and_reports_domains(
    tmp_path: Path,
) -> None:
    task = load_tasks(DEFAULT_TEST_TASK_PATH)[0]
    client = FixedActionClient([])
    run = run_model_experiment(
        [task],
        client=client,
        arms=["molhands"],
        output=tmp_path / "run-0",
        seed=0,
    )
    aggregate = aggregate_model_suite(
        [run],
        tasks=[task],
        models=[client.model],
        seeds=[0],
        arms=["molhands"],
        model_costs={client.model: (1.0, 2.0)},
    )
    summary = aggregate["aggregates"][client.model]["molhands"]
    assert summary["total"] == 1
    assert summary["success"] in {0, 1}
    assert summary["by_domain"]
    assert summary["estimated_cost"] is not None
    assert summary["estimated_cost"] > 0
    assert aggregate["task_families"] == {"atom_edit": 1}


def test_model_client_merges_provider_specific_request_body(
    monkeypatch,
) -> None:
    monkeypatch.setenv("TEST_MODEL_KEY", "not-a-secret")
    captured: dict[str, Any] = {}

    def fake_urlopen(request, timeout):
        del timeout
        captured.update(json.loads(request.data.decode("utf-8")))
        return _FakeHTTPResponse(
            {
                "id": "fake-response",
                "choices": [
                    {
                        "message": {"content": '{"ok":true}'},
                        "finish_reason": "stop",
                    }
                ],
                "usage": {"prompt_tokens": 2, "completion_tokens": 1},
            }
        )

    monkeypatch.setattr(
        "benchmarks.molhands_bench.model_client.urlopen",
        fake_urlopen,
    )
    client = OpenAICompatibleModelClient(
        model="test-model",
        base_url="https://example.invalid/v1",
        api_key_env="TEST_MODEL_KEY",
        fallback_api_key_envs=(),
        extra_body={"enable_thinking": False},
        send_seed=False,
    )
    client.complete(
        [{"role": "user", "content": "test"}],
        seed=7,
    )
    assert captured["enable_thinking"] is False
    assert "seed" not in captured


def test_model_client_enforces_a_shared_hard_budget(
    monkeypatch,
) -> None:
    monkeypatch.setenv("TEST_MODEL_KEY", "not-a-secret")

    def fake_urlopen(_request, timeout):
        del timeout
        return _FakeHTTPResponse(
            {
                "id": "budget-response",
                "choices": [
                    {
                        "message": {"content": '{"ok":true}'},
                        "finish_reason": "stop",
                    }
                ],
                "usage": {
                    "prompt_tokens": 1_000_000,
                    "completion_tokens": 1_000_000,
                },
            }
        )

    monkeypatch.setattr(
        "benchmarks.molhands_bench.model_client.urlopen",
        fake_urlopen,
    )
    budget = CostBudget(2.5)
    client = OpenAICompatibleModelClient(
        model="test-model",
        base_url="https://example.invalid/v1",
        api_key_env="TEST_MODEL_KEY",
        fallback_api_key_envs=(),
        input_cost_per_million=1.0,
        output_cost_per_million=2.0,
        budget=budget,
    )
    completion = client.complete([{"role": "user", "content": "test"}])
    assert completion.estimated_cost == 3.0
    assert budget.spent_cny == 3.0
    try:
        client.complete([{"role": "user", "content": "again"}])
    except BudgetExceededError:
        pass
    else:
        raise AssertionError("budget exhaustion should stop the next call")


def test_model_client_supports_responses_wire_api(monkeypatch) -> None:
    monkeypatch.setenv("TEST_MODEL_KEY", "not-a-secret")
    captured: dict[str, Any] = {}

    def fake_urlopen(request, timeout):
        del timeout
        captured["url"] = request.full_url
        captured.update(json.loads(request.data.decode("utf-8")))
        return _FakeHTTPResponse(
            {
                "id": "resp-test",
                "status": "completed",
                "output": [
                    {
                        "type": "message",
                        "content": [
                            {
                                "type": "output_text",
                                "text": '{"ok":true}',
                            }
                        ],
                    }
                ],
                "usage": {
                    "input_tokens": 20,
                    "output_tokens": 7,
                    "input_tokens_details": {"cached_tokens": 5},
                },
            }
        )

    monkeypatch.setattr(
        "benchmarks.molhands_bench.model_client.urlopen",
        fake_urlopen,
    )
    client = OpenAICompatibleModelClient(
        model="test-model",
        base_url="https://example.invalid/codex",
        api_key_env="TEST_MODEL_KEY",
        fallback_api_key_envs=(),
        send_seed=False,
        wire_api="responses",
    )
    completion = client.complete(
        [{"role": "user", "content": "test"}],
        response_format={"type": "json_object"},
    )
    assert captured["url"] == "https://example.invalid/codex/responses"
    assert captured["input"] == [{"role": "user", "content": "test"}]
    assert captured["text"] == {"format": {"type": "json_object"}}
    assert "messages" not in captured
    assert completion.content == '{"ok":true}'
    assert completion.response_id == "resp-test"
    assert completion.usage.input_tokens == 20
    assert completion.usage.cached_tokens == 5


def test_local_model_env_supports_secret_files_without_data_in_results(
    tmp_path: Path,
    monkeypatch,
) -> None:
    secret = tmp_path / "paratera.txt"
    secret.write_text("local-secret\n", encoding="utf-8")
    env_file = tmp_path / ".env"
    env_file.write_text(
        "PARATERA_API_KEY_FILE=paratera.txt\n"
        "PARATERA_BASE_URL=https://llmapi.paratera.com/v1\n",
        encoding="utf-8",
    )
    monkeypatch.delenv("PARATERA_API_KEY", raising=False)
    monkeypatch.delenv("PARATERA_BASE_URL", raising=False)

    loaded = load_local_model_env(env_file)
    assert loaded == ["PARATERA_BASE_URL", "PARATERA_API_KEY"]
    assert os.getenv("PARATERA_API_KEY") == "local-secret"
    assert "local-secret" not in " ".join(loaded)


def test_paratera_base_url_is_a_client_fallback(monkeypatch) -> None:
    monkeypatch.setenv("TEST_MODEL_KEY", "not-a-secret")
    monkeypatch.setenv(
        "PARATERA_BASE_URL",
        "https://llmapi.paratera.com/v1",
    )
    client = OpenAICompatibleModelClient(
        model="Qwen3.8-Flash",
        api_key_env="TEST_MODEL_KEY",
        fallback_api_key_envs=(),
    )
    assert client.chat_url == "https://llmapi.paratera.com/v1/chat/completions"


def test_paratera_catalog_snapshot_contains_chat_model_families() -> None:
    path = (
        Path(__file__).resolve().parents[1]
        / "benchmarks"
        / "paratera_models_20261202.json"
    )
    payload = json.loads(path.read_text(encoding="utf-8"))
    model_ids = {model["id"] for model in payload["models"]}
    assert payload["model_count"] == len(model_ids) == 93
    assert payload["mode_counts"]["chat"] == 68
    assert {
        "Qwen3.8-Flash",
        "Qwen3.8-Max",
        "DeepSeek-V4.1-Flash",
        "Kimi-K3.1-Pro",
        "MiniMax-M3",
        "GLM-5.3",
    } <= model_ids
