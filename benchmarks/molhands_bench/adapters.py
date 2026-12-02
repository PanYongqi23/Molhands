"""Paired free-form, checked, and MolHands model submission adapters."""

from __future__ import annotations

import json
import tempfile
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

from molhands import MolHands
from molhands.chemistry import validate_smiles
from molhands.errors import MolHandsError

from .model_client import ModelClientError, ModelCompletion
from .models import (
    ModelCallTrace,
    Submission,
    Task,
    ToolTrace,
)

PROMPT_VERSION = "molhands-edit-model-v1.2"

MOLHANDS_ACTIONS: dict[str, dict[str, Any]] = {
    "mutate_atom": {
        "candidate_id": "string",
        "atom_index": "integer",
        "new_element": "element symbol",
    },
    "change_bond": {
        "candidate_id": "string",
        "begin_atom_index": "integer",
        "end_atom_index": "integer",
        "order": "single | double | triple | aromatic",
    },
    "replace_substructure": {
        "candidate_id": "string",
        "old_smarts": "SMARTS string",
        "new_fragment_smiles": "SMILES string",
        "replace_all": "boolean",
        "limit": "integer",
    },
    "fuse_candidate_with_template": {
        "candidate_id": "string",
        "candidate_edge_id": "edge ID from parent context",
        "template_id": "template ID from template context",
        "template_edge_id": "edge ID from template context",
        "max_attempts": "optional integer; omit it to use the default 12",
    },
    "search_fused_cores": {
        "seed_template_id": "template ID",
        "seed_candidate_id": "candidate ID, use instead of seed_template_id",
        "template_ids": "list of template IDs",
        "min_rings": "integer",
        "max_rings": "integer",
        "max_results": "integer",
        "beam_width": "integer",
        "max_heavy_atoms": "integer",
        "aromatic_only": "boolean",
    },
}


class JSONModelClient(Protocol):
    model: str

    def complete(
        self,
        messages: Sequence[Mapping[str, str]],
        *,
        max_tokens: int = 1200,
        temperature: float = 0.0,
        seed: int | None = None,
        response_format: Mapping[str, Any] | None = None,
    ) -> ModelCompletion: ...


@dataclass(frozen=True)
class AdapterContext:
    client: JSONModelClient
    state_dir: Path
    seed: int = 0
    max_tokens: int = 1200
    max_semantic_corrections: int = 2
    max_schema_repairs: int = 1


@dataclass
class AdapterResult:
    submission: Submission
    calls: list[ModelCallTrace] = field(default_factory=list)
    tool_traces: list[ToolTrace] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


class ModelSubmissionAdapter(Protocol):
    arm: str

    def submit(self, task: Task, context: AdapterContext) -> AdapterResult: ...


class _AdapterResponseError(ValueError):
    pass


def _json_schema() -> dict[str, Any]:
    return {"type": "json_object"}


def _parse_json_content(content: str) -> dict[str, Any]:
    stripped = content.strip()
    if stripped.startswith("```"):
        lines = stripped.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        stripped = "\n".join(lines).strip()
    try:
        parsed = json.loads(stripped)
    except json.JSONDecodeError:
        start = stripped.find("{")
        end = stripped.rfind("}")
        if start < 0 or end <= start:
            raise
        parsed = json.loads(stripped[start : end + 1])
    if not isinstance(parsed, dict):
        raise _AdapterResponseError("response JSON must be an object")
    return parsed


def _validate_freeform(parsed: dict[str, Any]) -> None:
    outcome = parsed.get("outcome")
    if outcome not in {"structure", "rejected"}:
        raise _AdapterResponseError(
            "outcome must be either 'structure' or 'rejected'"
        )
    if outcome == "structure" and not str(parsed.get("smiles") or "").strip():
        raise _AdapterResponseError("structure outcomes require a non-empty smiles")
    if outcome == "rejected" and not str(parsed.get("message") or "").strip():
        raise _AdapterResponseError("rejected outcomes require an explanatory message")


def _validate_action(parsed: dict[str, Any]) -> None:
    action = parsed.get("action")
    if action not in {*MOLHANDS_ACTIONS, "reject"}:
        raise _AdapterResponseError(
            "action must be one of: " + ", ".join((*MOLHANDS_ACTIONS, "reject"))
        )
    arguments = parsed.get("arguments")
    if not isinstance(arguments, dict):
        raise _AdapterResponseError("arguments must be a JSON object")
    if action == "reject" and not str(arguments.get("message") or "").strip():
        raise _AdapterResponseError(
            "reject actions require an explanatory message"
        )


def _request_json(
    *,
    messages: list[dict[str, str]],
    context: AdapterContext,
    calls: list[ModelCallTrace],
    prompt_version: str,
    validator: Callable[[dict[str, Any]], None],
) -> dict[str, Any]:
    max_schema_repairs = max(0, context.max_schema_repairs)
    current_messages = messages
    for repair_index in range(max_schema_repairs + 1):
        try:
            completion = context.client.complete(
                current_messages,
                max_tokens=context.max_tokens,
                temperature=0.0,
                seed=context.seed,
                response_format=_json_schema(),
            )
        except ModelClientError as exc:
            calls.append(
                ModelCallTrace(
                    step=len(calls) + 1,
                    purpose="schema_repair" if repair_index else "submission",
                    prompt_version=prompt_version,
                    request_messages=current_messages,
                    error_type=type(exc).__name__,
                    error_message=str(exc),
                )
            )
            raise

        parsed: dict[str, Any] | None = None
        parse_error: Exception | None = None
        try:
            parsed = _parse_json_content(completion.content)
            validator(parsed)
        except (json.JSONDecodeError, _AdapterResponseError, ValueError) as exc:
            parse_error = exc

        calls.append(
            ModelCallTrace(
                step=len(calls) + 1,
                purpose="schema_repair" if repair_index else "submission",
                prompt_version=prompt_version,
                request_messages=current_messages,
                response_id=completion.response_id,
                response_text=completion.content,
                parsed_response=parsed,
                usage=completion.usage,
                latency_seconds=completion.latency_seconds,
                estimated_cost=completion.estimated_cost,
                finish_reason=completion.finish_reason,
                error_type=(
                    type(parse_error).__name__ if parse_error is not None else None
                ),
                error_message=(
                    str(parse_error) if parse_error is not None else None
                ),
            )
        )
        if parse_error is None:
            return parsed  # type: ignore[return-value]
        if repair_index >= max_schema_repairs:
            raise _AdapterResponseError(
                f"model JSON did not satisfy the submission schema: {parse_error}"
            )
        current_messages = [
            *current_messages,
            {"role": "assistant", "content": completion.content},
            {
                "role": "user",
                "content": (
                    "Your previous response failed schema validation: "
                    f"{parse_error}. Return one corrected JSON object only."
                ),
            },
        ]
    raise AssertionError("unreachable schema repair loop")


def _compact_inspection(editor: MolHands, candidate_id: str) -> dict[str, Any]:
    inspected = editor.inspect_candidate(candidate_id)
    candidate = inspected["candidate"]
    return {
        "candidate_id": candidate_id,
        "canonical_smiles": candidate["canonical_smiles"],
        "molecular_formula": candidate["molecular_formula"],
        "atoms": inspected["structure"]["atoms"],
        "bonds": inspected["structure"]["bonds"],
        "fusion_edges": inspected["fusion_edges"],
    }


def _template_context(editor: MolHands, instruction: str) -> list[dict[str, Any]]:
    instruction_folded = instruction.casefold()
    output = []
    for template in editor.list_fragment_templates(limit=200):
        if (
            template.template_id.casefold() not in instruction_folded
            and template.name.casefold() not in instruction_folded
        ):
            continue
        output.append(
            {
                "template_id": template.template_id,
                "name": template.name,
                "smiles": template.smiles,
                "kind": template.kind,
                "tags": template.tags,
                "heavy_atoms": template.heavy_atoms,
                "ring_count": template.ring_count,
                "fusion_edges": [
                    edge.model_dump(mode="json") for edge in template.fusion_edges
                ],
            }
        )
    return output


def build_task_context(
    task: Task,
    *,
    include_templates: bool,
    include_operations: bool = False,
) -> tuple[dict[str, Any], MolHands, tempfile.TemporaryDirectory[str]]:
    temporary = tempfile.TemporaryDirectory(
        prefix=f"molhands-model-{task.task_id}-"
    )
    editor = MolHands(
        profile="general",
        state_dir=Path(temporary.name),
        enforce_profile=False,
    )
    parents = [
        editor.register_reference(smiles, label=f"benchmark:parent:{index}")
        for index, smiles in enumerate(task.parent_smiles)
    ]
    context: dict[str, Any] = {
        "instruction": task.instruction,
        "parents": [
            _compact_inspection(editor, parent.candidate_id) for parent in parents
        ],
    }
    if include_templates:
        context["templates"] = _template_context(editor, task.instruction)
    if include_operations:
        context["operations"] = MOLHANDS_ACTIONS
    return context, editor, temporary


def _freeform_messages(context_payload: Mapping[str, Any]) -> list[dict[str, str]]:
    return [
        {
            "role": "system",
            "content": (
                "You are a computational molecular editor. Follow the requested "
                "edit exactly. Return JSON only. For a possible structure use "
                '{"outcome":"structure","smiles":"...",'
                '"claimed_change":"..."}. If the requested operation is '
                "infeasible or invalid, use "
                '{"outcome":"rejected","error_type":"...","message":"..."}. '
                "Use only the instruction and supplied parent context."
            ),
        },
        {
            "role": "user",
            "content": json.dumps(
                context_payload,
                ensure_ascii=False,
                sort_keys=True,
            ),
        },
    ]


def _action_messages(context_payload: Mapping[str, Any]) -> list[dict[str, str]]:
    return [
        {
            "role": "system",
            "content": (
                "You are a computational molecular editor using MolHands. You "
                "may only choose one operation from the supplied operation "
                "catalog. MolHands constructs and validates the structure. "
                "Return JSON only as "
                '{"action":"operation_name","arguments":{...}}. '
                "Use candidate, atom, bond, and fusion-edge IDs from context "
                "exactly as supplied. Include only arguments stated in the "
                "instruction or required by the operation; omit unspecified "
                "optional arguments so backend defaults apply. Attempt the "
                "requested operation first. "
                "Only after the tool returns an actionable error may you return "
                '{"action":"reject","arguments":{"message":"..."}} instead of '
                "inventing a replacement structure."
            ),
        },
        {
            "role": "user",
            "content": json.dumps(
                context_payload,
                ensure_ascii=False,
                sort_keys=True,
            ),
        },
    ]


def _submission_from_freeform(parsed: Mapping[str, Any]) -> Submission:
    if parsed["outcome"] == "rejected":
        return Submission(
            outcome="rejected",
            error_type=str(parsed.get("error_type") or "ModelRejectedTask"),
            message=str(parsed.get("message") or ""),
            metadata={"claimed_change": parsed.get("claimed_change")},
        )
    return Submission(
        outcome="structure",
        structures=[str(parsed["smiles"])],
        claimed_change=(
            str(parsed["claimed_change"])
            if parsed.get("claimed_change") is not None
            else None
        ),
    )


def _generic_structure_check(
    submission: Submission,
    parent_smiles: Sequence[str],
) -> str | None:
    if submission.outcome != "structure" or not submission.structures:
        return None
    report = validate_smiles(submission.structures[0])
    if not report.valid or report.canonical_smiles is None:
        return "invalid or disconnected structure: " + "; ".join(report.messages)
    parent_canonical = {
        value
        for smiles in parent_smiles
        if (value := validate_smiles(smiles).canonical_smiles) is not None
    }
    if report.canonical_smiles in parent_canonical:
        return "the submitted structure is canonically unchanged from the parent"
    return None


class FreeformSubmissionAdapter:
    arm = "freeform"

    def submit(self, task: Task, context: AdapterContext) -> AdapterResult:
        context_payload, _editor, temporary = build_task_context(
            task,
            include_templates=False,
        )
        calls: list[ModelCallTrace] = []
        try:
            messages = _freeform_messages(context_payload)
            try:
                parsed = _request_json(
                    messages=messages,
                    context=context,
                    calls=calls,
                    prompt_version=f"{PROMPT_VERSION}-freeform",
                    validator=_validate_freeform,
                )
                submission = _submission_from_freeform(parsed)
            except (ModelClientError, _AdapterResponseError, json.JSONDecodeError) as exc:
                submission = Submission(
                    outcome="failed",
                    message=f"{type(exc).__name__}: {exc}",
                )
        finally:
            temporary.cleanup()
        return AdapterResult(
            submission=submission,
            calls=calls,
            metadata={"semantic_corrections": 0},
        )


class CheckedSubmissionAdapter:
    arm = "checked"

    def submit(self, task: Task, context: AdapterContext) -> AdapterResult:
        context_payload, _editor, temporary = build_task_context(
            task,
            include_templates=False,
        )
        calls: list[ModelCallTrace] = []
        messages = _freeform_messages(context_payload)
        feedback: list[str] = []
        submission = Submission(
            outcome="failed",
            message="model did not produce a valid submission",
        )
        try:
            for correction in range(context.max_semantic_corrections + 1):
                try:
                    parsed = _request_json(
                        messages=messages,
                        context=context,
                        calls=calls,
                        prompt_version=f"{PROMPT_VERSION}-checked",
                        validator=_validate_freeform,
                    )
                except (
                    ModelClientError,
                    _AdapterResponseError,
                    json.JSONDecodeError,
                ) as exc:
                    return AdapterResult(
                        submission=Submission(
                            outcome="failed",
                            message=f"{type(exc).__name__}: {exc}",
                        ),
                        calls=calls,
                        metadata={
                            "semantic_corrections": correction,
                            "feedback": feedback,
                        },
                    )

                submission = _submission_from_freeform(parsed)
                check_error = _generic_structure_check(
                    submission,
                    task.parent_smiles,
                )
                if check_error is None:
                    return AdapterResult(
                        submission=submission,
                        calls=calls,
                        metadata={
                            "semantic_corrections": correction,
                            "feedback": feedback,
                        },
                    )
                feedback.append(check_error)
                if correction >= context.max_semantic_corrections:
                    break
                messages = [
                    *messages,
                    {"role": "assistant", "content": json.dumps(parsed)},
                    {
                        "role": "user",
                        "content": (
                            f"CHECK_FAILED: {check_error}. Return one corrected "
                            "JSON object using the same schema."
                        ),
                    },
                ]
            return AdapterResult(
                submission=submission,
                calls=calls,
                metadata={
                    "semantic_corrections": context.max_semantic_corrections,
                    "feedback": feedback,
                },
            )
        finally:
            temporary.cleanup()


def _execute_action(
    editor: MolHands,
    parsed: Mapping[str, Any],
    *,
    step: int,
) -> tuple[Submission, ToolTrace]:
    action = str(parsed["action"])
    arguments = dict(parsed.get("arguments") or {})
    if action == "reject":
        raise ValueError("reject must be handled by the caller after tool errors")

    try:
        result = getattr(editor, action)(**arguments)
    except (MolHandsError, TypeError, ValueError) as exc:
        trace = ToolTrace(
            step=step,
            action=action,
            arguments=arguments,
            status="error",
            error_type=type(exc).__name__,
            message=str(exc),
        )
        return (
            Submission(
                outcome="rejected",
                error_type=type(exc).__name__,
                message=str(exc),
                metadata={"last_action": parsed},
            ),
            trace,
        )

    candidates = result if isinstance(result, list) else [result]
    if not candidates:
        error = ValueError("operation returned no candidates")
        return (
            Submission(
                outcome="failed",
                message=str(error),
                metadata={"last_action": parsed},
            ),
            ToolTrace(
                step=step,
                action=action,
                arguments=arguments,
                status="error",
                error_type=type(error).__name__,
                message=str(error),
            ),
        )
    return (
        Submission(
            outcome="structure",
            structures=[candidate.canonical_smiles for candidate in candidates],
            metadata={
                "candidate_ids": [
                    candidate.candidate_id for candidate in candidates
                ],
                "action": parsed,
            },
        ),
        ToolTrace(
            step=step,
            action=action,
            arguments=arguments,
            status="candidate",
            candidate_ids=[candidate.candidate_id for candidate in candidates],
            structures=[candidate.canonical_smiles for candidate in candidates],
        ),
    )


class MolHandsSubmissionAdapter:
    arm = "molhands"

    def submit(self, task: Task, context: AdapterContext) -> AdapterResult:
        instruction_folded = task.instruction.casefold()
        include_templates = any(
            marker in instruction_folded
            for marker in ("融合", "模板", "fuse", "template", "fused")
        )
        context_payload, editor, temporary = build_task_context(
            task,
            include_templates=include_templates,
            include_operations=True,
        )
        calls: list[ModelCallTrace] = []
        tool_traces: list[ToolTrace] = []
        messages = _action_messages(context_payload)
        feedback: list[str] = []
        submission = Submission(
            outcome="failed",
            message="model did not produce a successful MolHands operation",
        )
        errors_before_success = 0
        try:
            for correction in range(context.max_semantic_corrections + 1):
                try:
                    parsed = _request_json(
                        messages=messages,
                        context=context,
                        calls=calls,
                        prompt_version=f"{PROMPT_VERSION}-molhands",
                        validator=_validate_action,
                    )
                except (
                    ModelClientError,
                    _AdapterResponseError,
                    json.JSONDecodeError,
                ) as exc:
                    return AdapterResult(
                        submission=Submission(
                            outcome="failed",
                            message=f"{type(exc).__name__}: {exc}",
                        ),
                        calls=calls,
                        tool_traces=tool_traces,
                        metadata={
                            "semantic_corrections": correction,
                            "feedback": feedback,
                            "tool_errors_before_success": errors_before_success,
                        },
                    )

                if parsed.get("action") == "reject":
                    previous_errors = [
                        trace
                        for trace in tool_traces
                        if trace.status == "error"
                    ]
                    if previous_errors:
                        actual = previous_errors[-1]
                        submission = Submission(
                            outcome="rejected",
                            error_type=actual.error_type,
                            message=actual.message,
                            metadata={"last_action": parsed},
                        )
                        tool_traces.append(
                            ToolTrace(
                                step=len(tool_traces) + 1,
                                action="reject",
                                arguments=dict(parsed.get("arguments") or {}),
                                status="rejected",
                                error_type=actual.error_type,
                                message=actual.message,
                            )
                        )
                        return AdapterResult(
                            submission=submission,
                            calls=calls,
                            tool_traces=tool_traces,
                            metadata={
                                "semantic_corrections": correction,
                                "feedback": feedback,
                                "tool_errors_before_success": errors_before_success,
                                "recovered_from_tool_error": False,
                            },
                        )
                    reject_error = (
                        "reject is only valid after MolHands returns an actual "
                        "tool error; attempt the requested operation first"
                    )
                    tool_traces.append(
                        ToolTrace(
                            step=len(tool_traces) + 1,
                            action="reject",
                            arguments=dict(parsed.get("arguments") or {}),
                            status="error",
                            error_type="RejectRequiresToolError",
                            message=reject_error,
                        )
                    )
                    feedback.append(reject_error)
                    if correction >= context.max_semantic_corrections:
                        submission = Submission(
                            outcome="failed",
                            message=reject_error,
                        )
                        break
                    messages = [
                        *messages,
                        {"role": "assistant", "content": json.dumps(parsed)},
                        {
                            "role": "user",
                            "content": (
                                "REJECT_REQUIRES_TOOL_ERROR: "
                                + reject_error
                                + ". Choose the requested operation now."
                            ),
                        },
                    ]
                    continue

                submission, tool_trace = _execute_action(
                    editor,
                    parsed,
                    step=len(tool_traces) + 1,
                )
                tool_traces.append(tool_trace)
                if tool_trace.status != "error":
                    return AdapterResult(
                        submission=submission,
                        calls=calls,
                        tool_traces=tool_traces,
                        metadata={
                            "semantic_corrections": correction,
                            "feedback": feedback,
                            "tool_errors_before_success": errors_before_success,
                            "recovered_from_tool_error": errors_before_success > 0,
                        },
                    )

                errors_before_success += 1
                feedback.append(
                    f"{tool_trace.error_type}: {tool_trace.message}"
                )
                if correction >= context.max_semantic_corrections:
                    break
                messages = [
                    *messages,
                    {"role": "assistant", "content": json.dumps(parsed)},
                    {
                        "role": "user",
                        "content": (
                            "TOOL_ERROR: "
                            + feedback[-1]
                            + "\nChoose one corrected operation using only IDs "
                            "from the supplied context. If the instruction asks "
                            "you to report an invalid operation, return the "
                            "reject action with the actual error message."
                        ),
                    },
                ]
            return AdapterResult(
                submission=submission,
                calls=calls,
                tool_traces=tool_traces,
                metadata={
                    "semantic_corrections": context.max_semantic_corrections,
                    "feedback": feedback,
                    "tool_errors_before_success": errors_before_success,
                    "recovered_from_tool_error": False,
                },
            )
        finally:
            temporary.cleanup()


ADAPTERS: dict[str, Callable[[], ModelSubmissionAdapter]] = {
    "freeform": FreeformSubmissionAdapter,
    "checked": CheckedSubmissionAdapter,
    "molhands": MolHandsSubmissionAdapter,
}
