"""Paired free-form, checked, and MolHands model submission adapters."""

from __future__ import annotations

import asyncio
import json
import os
import re
import subprocess
import sys
import tempfile
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

from mcp.server.mcpserver.exceptions import ToolError

from molhands import MolHands
from molhands.chemistry import validate_smiles
from molhands.errors import MolHandsError

from .generic_mcp import GenericChemistryMCP
from .model_client import ModelClientError, ModelCompletion
from .models import (
    ModelCallTrace,
    Submission,
    Task,
    ToolTrace,
)
from .robustness import actualize_index_keys, index_permutation

PROMPT_VERSION = "molhands-edit-model-v1.6"

REPLACEMENT_FRAGMENT_ARGUMENT = (
    "complete connected SMILES fragment. For a neutral element replacement, "
    "use the ordinary unbracketed element symbol (for example N, O, F, or Cl); "
    "bracket notation changes valence and [N] is a radical. Use [NH2] only for "
    "an explicitly requested amino fragment. For a multi-atom substituent, "
    "place one * dummy atom at the parent-facing attachment atom, for example "
    "*OC for methoxy or *CO for hydroxymethyl; the dummy atom is removed "
    "before construction."
)
REPLACEMENT_OLD_ATTACHMENT_ARGUMENT = (
    "optional zero-based atom index in old_smarts that receives the parent-side "
    "bond. Omit it when every match has one unambiguous parent-side bond; the "
    "backend infers that atom."
)
REPLACEMENT_NEW_ATTACHMENT_ARGUMENT = (
    "optional zero-based atom index in new_fragment_smiles that bonds to the "
    "parent. Use this fallback only when the fragment has no * dummy atom."
)
REPLACE_ALL_ARGUMENT = (
    "optional boolean, default false. False replaces one matching site per "
    "candidate; true replaces every match. Use true only when the instruction "
    "explicitly asks for all/every match."
)

RDKIT_TOOL_ACTIONS: dict[str, dict[str, Any]] = {
    "rdkit_apply_smiles": {
        "smiles": "complete SMILES authored by the model",
    },
    "rdkit_mutate_atom": {
        "molecule_id": "string",
        "atom_index": "integer",
        "new_element": "element symbol",
    },
    "rdkit_change_bond": {
        "molecule_id": "string",
        "begin_atom_index": "integer",
        "end_atom_index": "integer",
        "order": "single | double | triple | aromatic",
    },
    "rdkit_replace_substructure": {
        "molecule_id": "string",
        "old_smarts": (
            "SMARTS query expressing the requested substructure; copy it "
            "exactly when the instruction provides one"
        ),
        "new_fragment_smiles": REPLACEMENT_FRAGMENT_ARGUMENT,
        "old_attachment_atom_index": REPLACEMENT_OLD_ATTACHMENT_ARGUMENT,
        "new_attachment_atom_index": REPLACEMENT_NEW_ATTACHMENT_ARGUMENT,
        "replace_all": REPLACE_ALL_ARGUMENT,
        "limit": "optional integer, default 10; caps returned candidates",
    },
}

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
    "invert_atom_stereocenter": {
        "candidate_id": "string",
        "atom_index": "integer for an atom with an assigned R/S center",
    },
    "set_atom_stereocenter": {
        "candidate_id": "string",
        "atom_index": "integer for a tetrahedral stereocenter",
        "configuration": "R | S",
    },
    "clear_atom_stereocenter": {
        "candidate_id": "string",
        "atom_index": "integer for an atom with an assigned R/S center",
    },
    "replace_substructure": {
        "candidate_id": "string",
        "old_smarts": (
            "SMARTS query expressing the requested substructure; copy it "
            "exactly when the instruction provides one"
        ),
        "new_fragment_smiles": REPLACEMENT_FRAGMENT_ARGUMENT,
        "old_attachment_atom_index": REPLACEMENT_OLD_ATTACHMENT_ARGUMENT,
        "new_attachment_atom_index": REPLACEMENT_NEW_ATTACHMENT_ARGUMENT,
        "replace_all": REPLACE_ALL_ARGUMENT,
        "limit": "optional integer, default 10; caps returned candidates",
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

MOLHANDS_UNGUARDED_ACTION = {
    "submit_smiles": {
        "smiles": "complete model-authored SMILES; bypasses candidate lineage",
    }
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


def _validate_action(
    parsed: dict[str, Any],
    *,
    allow_smiles_fallback: bool = False,
) -> None:
    action = parsed.get("action")
    allowed = {*MOLHANDS_ACTIONS, "reject"}
    if allow_smiles_fallback:
        allowed.add("submit_smiles")
    if action not in allowed:
        raise _AdapterResponseError(
            "action must be one of: " + ", ".join(sorted(allowed))
        )
    arguments = parsed.get("arguments")
    if not isinstance(arguments, dict):
        raise _AdapterResponseError("arguments must be a JSON object")
    if action == "reject" and not str(arguments.get("message") or "").strip():
        raise _AdapterResponseError(
            "reject actions require an explanatory message"
        )
    if (
        action == "submit_smiles"
        and not str(arguments.get("smiles") or "").strip()
    ):
        raise _AdapterResponseError(
            "submit_smiles requires a non-empty smiles argument"
        )


def _validate_code_response(parsed: dict[str, Any]) -> None:
    outcome = parsed.get("outcome")
    if outcome == "rejected":
        if not str(parsed.get("message") or "").strip():
            raise _AdapterResponseError(
                "rejected code outcomes require an explanatory message"
            )
        return
    if not str(parsed.get("code") or "").strip():
        raise _AdapterResponseError("code responses require a non-empty code field")


def _validate_generic_action(parsed: dict[str, Any]) -> None:
    action = parsed.get("action")
    if action not in {*RDKIT_TOOL_ACTIONS, "reject"}:
        raise _AdapterResponseError(
            "action must be one of: "
            + ", ".join((*RDKIT_TOOL_ACTIONS, "reject"))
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


def _compact_inspection(
    editor: MolHands,
    candidate_id: str,
    *,
    instruction: str,
    task: Task | None = None,
) -> dict[str, Any]:
    inspected = editor.inspect_candidate(candidate_id)
    candidate = inspected["candidate"]
    output = {
        "candidate_id": candidate_id,
        "canonical_smiles": candidate["canonical_smiles"],
        "molecular_formula": candidate["molecular_formula"],
        "heavy_atoms": candidate["validation"]["heavy_atoms"],
        "atoms": inspected["structure"]["atoms"],
        "bonds": inspected["structure"]["bonds"],
        "fusion_edges": inspected["fusion_edges"],
    }
    index_mapping = index_permutation(task) if task is not None else None
    display_index = (
        lambda value: (
            index_mapping.get(int(value), int(value))
            if index_mapping is not None
            else int(value)
        )
    )
    heavy_atoms = int(candidate["validation"]["heavy_atoms"] or 0)
    if heavy_atoms > 40:
        referenced_indices = {
            int(value)
            for value in re.findall(r"\d+", instruction)
            if int(value) < heavy_atoms
        }
        output["atoms"] = [
            atom
            for atom in output["atoms"]
            if display_index(atom["atom_index"]) in referenced_indices
        ]
        output["bonds"] = [
            bond
            for bond in output["bonds"]
            if display_index(bond["begin_atom_index"]) in referenced_indices
            and display_index(bond["end_atom_index"]) in referenced_indices
        ]
        output["fusion_edges"] = []
        output["context_note"] = (
            "Large molecule: only atom and bond indices explicitly referenced "
            "by the instruction are expanded. Use canonical_smiles for the "
            "full graph."
        )
    if index_mapping is not None:
        for atom in output["atoms"]:
            atom["atom_index"] = display_index(atom["atom_index"])
            atom["neighbor_indices"] = [
                display_index(value) for value in atom["neighbor_indices"]
            ]
        for bond in output["bonds"]:
            bond["begin_atom_index"] = display_index(bond["begin_atom_index"])
            bond["end_atom_index"] = display_index(bond["end_atom_index"])
        output["context_note"] = (
            output.get("context_note", "")
            + (" " if output.get("context_note") else "")
            + "The displayed atom and bond indices are interface aliases; use "
            "them exactly as supplied."
        ).strip()
    return output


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
            _compact_inspection(
                editor,
                parent.candidate_id,
                instruction=task.instruction,
                task=task,
            )
            for parent in parents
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


def _action_messages(
    context_payload: Mapping[str, Any],
    *,
    allow_smiles_fallback: bool = False,
    interface_name: str = "MolHands",
) -> list[dict[str, str]]:
    fallback_instruction = (
        " The ablation also exposes submit_smiles, which accepts a complete "
        "model-authored structure without a candidate identity. You may use "
        "that action when you believe it expresses the request."
        if allow_smiles_fallback
        else ""
    )
    return [
        {
            "role": "system",
            "content": (
                f"You are a computational molecular editor using {interface_name}. "
                "You may only choose one operation from the supplied operation "
                f"catalog. {interface_name} constructs and validates the structure. "
                "Return JSON only as "
                '{"action":"operation_name","arguments":{...}}. '
                "Use candidate, atom, bond, and fusion-edge IDs from context "
                "exactly as supplied. Include only arguments stated in the "
                "instruction or required by the operation; omit unspecified "
                "optional arguments so backend defaults apply. For a neutral "
                "element replacement, put its ordinary unbracketed SMILES "
                "symbol in new_fragment_smiles; do not copy SMARTS brackets "
                "from old_smarts. For a request to replace any one matching "
                "site, use replace_all=false or omit it. For a multi-atom "
                "substituent, place one * dummy atom at the parent-facing "
                "attachment atom in new_fragment_smiles, for example *OC for "
                "methoxy or *CO for hydroxymethyl. "
                "Omit old_attachment_atom_index when a match has one "
                "unambiguous parent-side bond; specify it when multiple query "
                "atoms can connect to the parent. Attempt the requested "
                "operation first. "
                "Only after the tool returns an actionable error may you return "
                '{"action":"reject","arguments":{"message":"..."}} instead of '
                "inventing a replacement structure."
                + fallback_instruction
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
    task: Task | None = None,
    candidate_aliases: Mapping[str, str] | None = None,
    allow_smiles_fallback: bool = False,
) -> tuple[Submission, ToolTrace]:
    action = str(parsed["action"])
    arguments = dict(parsed.get("arguments") or {})
    if action == "reject":
        raise ValueError("reject must be handled by the caller after tool errors")
    if action == "submit_smiles":
        if not allow_smiles_fallback:
            raise ValueError("submit_smiles is disabled for this arm")
        smiles = str(arguments.get("smiles") or "")
        report = validate_smiles(smiles)
        if not report.valid or report.canonical_smiles is None:
            error = ValueError(
                "submitted SMILES is invalid: " + "; ".join(report.messages)
            )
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
                structures=[report.canonical_smiles],
                claimed_change="model-authored complete SMILES",
                metadata={"last_action": parsed, "guard_bypassed": True},
            ),
            ToolTrace(
                step=step,
                action=action,
                arguments=arguments,
                status="candidate",
                structures=[report.canonical_smiles],
            ),
        )

    if (
        candidate_aliases
        and isinstance(arguments.get("candidate_id"), str)
    ):
        alias = str(arguments["candidate_id"])
        if alias in candidate_aliases:
            arguments["candidate_id"] = candidate_aliases[alias]
    if task is not None:
        arguments = actualize_index_keys(task, arguments)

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
    use_candidate_aliases = False
    allow_smiles_fallback = False
    interface_name = "MolHands"
    prompt_slug = "molhands"

    def _submit_multistep(
        self,
        task: Task,
        context: AdapterContext,
    ) -> AdapterResult:
        context_payload, editor, temporary = build_task_context(
            task,
            include_templates=False,
            include_operations=True,
        )
        calls: list[ModelCallTrace] = []
        tool_traces: list[ToolTrace] = []
        feedback: list[str] = []
        corrections_used = 0
        tool_errors = 0
        completed: list[dict[str, Any]] = []
        current_id = str(context_payload["parents"][0]["candidate_id"])
        try:
            for step_index in range(1, len(task.steps) + 1):
                step_succeeded = False
                current_response: dict[str, Any] | None = None
                for correction in range(context.max_semantic_corrections + 1):
                    current_inspection = _compact_inspection(
                        editor,
                        current_id,
                        instruction=task.instruction,
                        task=task,
                    )
                    if self.use_candidate_aliases:
                        current_inspection["candidate_id"] = "current"
                    visible_completed = [
                        {
                            **item,
                            **(
                                {"candidate_id": "current"}
                                if self.use_candidate_aliases
                                else {}
                            ),
                        }
                        for item in completed
                    ]
                    payload = {
                        **context_payload,
                        "parents": [current_inspection],
                        "progress": {
                            "completed_steps": len(completed),
                            "current_step": step_index,
                            "remaining_steps": len(task.steps) - step_index + 1,
                            "completed_actions": visible_completed,
                        },
                    }
                    messages = _action_messages(
                        payload,
                        interface_name=self.interface_name,
                    )
                    try:
                        parsed = _request_json(
                            messages=messages,
                            context=context,
                            calls=calls,
                            prompt_version=(
                                f"{PROMPT_VERSION}-{self.prompt_slug}-multistep"
                            ),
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
                                "semantic_corrections": corrections_used,
                                "feedback": feedback,
                                "tool_errors_before_success": tool_errors,
                                "completed_steps": completed,
                            },
                        )

                    current_response = parsed
                    if parsed.get("action") == "reject":
                        message = (
                            "reject is not valid before the requested "
                            "multistep operation has failed"
                        )
                        feedback.append(message)
                        tool_traces.append(
                            ToolTrace(
                                step=len(tool_traces) + 1,
                                action="reject",
                                arguments=dict(parsed.get("arguments") or {}),
                                status="error",
                                error_type="RejectRequiresToolError",
                                message=message,
                            )
                        )
                        corrections_used += 1
                        continue

                    submission, trace = _execute_action(
                        editor,
                        parsed,
                        step=len(tool_traces) + 1,
                        task=task,
                        candidate_aliases=(
                            {"current": current_id}
                            if self.use_candidate_aliases
                            else None
                        ),
                    )
                    tool_traces.append(trace)
                    if trace.status == "candidate":
                        candidate_ids = submission.metadata.get("candidate_ids") or []
                        if not candidate_ids:
                            raise RuntimeError("successful action returned no candidate IDs")
                        current_id = str(candidate_ids[0])
                        completed.append(
                            {
                                "step": step_index,
                                "action": parsed.get("action"),
                                "arguments": parsed.get("arguments"),
                                "candidate_id": (
                                    "current"
                                    if self.use_candidate_aliases
                                    else current_id
                                ),
                                "canonical_smiles": submission.structures[0],
                            }
                        )
                        step_succeeded = True
                        break

                    tool_errors += 1
                    feedback.append(
                        f"{trace.error_type}: {trace.message}"
                    )
                    corrections_used += 1
                    if correction >= context.max_semantic_corrections:
                        break

                if not step_succeeded:
                    return AdapterResult(
                        submission=Submission(
                            outcome="failed",
                            message=(
                                f"model did not complete step {step_index} of "
                                f"{len(task.steps)}"
                            ),
                            metadata={"last_action": current_response},
                        ),
                        calls=calls,
                        tool_traces=tool_traces,
                        metadata={
                            "semantic_corrections": corrections_used,
                            "feedback": feedback,
                            "tool_errors_before_success": tool_errors,
                            "completed_steps": completed,
                        },
                    )

            candidate = editor.store.get(current_id)
            return AdapterResult(
                submission=Submission(
                    outcome="structure",
                    structures=[candidate.canonical_smiles],
                    metadata={
                        **(
                            {}
                            if self.use_candidate_aliases
                            else {"candidate_id": current_id}
                        ),
                        "step_count": len(completed),
                        "completed_steps": completed,
                    },
                ),
                calls=calls,
                tool_traces=tool_traces,
                metadata={
                    "semantic_corrections": corrections_used,
                    "feedback": feedback,
                    "tool_errors_before_success": tool_errors,
                    "recovered_from_tool_error": tool_errors > 0,
                    "completed_steps": completed,
                },
            )
        finally:
            temporary.cleanup()

    def submit(self, task: Task, context: AdapterContext) -> AdapterResult:
        if task.steps:
            return self._submit_multistep(task, context)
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
        candidate_aliases: dict[str, str] | None = None
        if self.use_candidate_aliases:
            candidate_aliases = {}
            for index, parent in enumerate(context_payload["parents"]):
                actual_id = str(parent["candidate_id"])
                alias = f"parent-{index}"
                parent["candidate_id"] = alias
                candidate_aliases[alias] = actual_id
        if self.allow_smiles_fallback:
            context_payload["operations"] = {
                **context_payload["operations"],
                **MOLHANDS_UNGUARDED_ACTION,
            }
        calls: list[ModelCallTrace] = []
        tool_traces: list[ToolTrace] = []
        messages = _action_messages(
            context_payload,
            allow_smiles_fallback=self.allow_smiles_fallback,
            interface_name=self.interface_name,
        )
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
                        prompt_version=f"{PROMPT_VERSION}-{self.prompt_slug}",
                        validator=lambda value: _validate_action(
                            value,
                            allow_smiles_fallback=self.allow_smiles_fallback,
                        ),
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
                    task=task,
                    candidate_aliases=candidate_aliases,
                    allow_smiles_fallback=self.allow_smiles_fallback,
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


def _code_messages(context_payload: Mapping[str, Any]) -> list[dict[str, str]]:
    return [
        {
            "role": "system",
            "content": (
                "You are a computational chemist writing a short, deterministic "
                "RDKit script. The code may import only rdkit. It must assign "
                "`result_smiles` to one SMILES string or a list of SMILES strings. "
                "Do not read files, access environment variables, use subprocesses, "
                "or perform network I/O. Return JSON only as "
                '{"code":"python source","claimed_change":"..."}. If the requested '
                "operation is clearly invalid, return "
                '{"outcome":"rejected","error_type":"...","message":"..."} '
                "instead. The parent structure is supplied in the user context."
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


def _clean_parent_context(context_payload: Mapping[str, Any]) -> dict[str, Any]:
    parents = []
    for parent in context_payload.get("parents", []):
        parents.append(
            {
                key: value
                for key, value in parent.items()
                if key not in {"candidate_id", "fusion_edges"}
            }
        )
    return {
        "instruction": context_payload["instruction"],
        "parents": parents,
    }


def _run_rdkit_code(code: str) -> dict[str, Any]:
    runner = Path(__file__).with_name("code_runner.py")
    environment = {
        "PYTHONIOENCODING": "utf-8",
        "PYTHONDONTWRITEBYTECODE": "1",
        "SYSTEMROOT": os.environ.get("SYSTEMROOT", ""),
        "WINDIR": os.environ.get("WINDIR", ""),
        "TEMP": os.environ.get("TEMP", ""),
        "TMP": os.environ.get("TMP", ""),
    }
    completed = subprocess.run(
        [sys.executable, "-I", str(runner)],
        input=json.dumps({"code": code}, ensure_ascii=False),
        text=True,
        encoding="utf-8",
        capture_output=True,
        timeout=20,
        cwd=Path(__file__).resolve().parents[2],
        env=environment,
        check=False,
    )
    if completed.returncode != 0:
        detail = completed.stderr.strip() or completed.stdout.strip()
        return {
            "ok": False,
            "error_type": "CodeProcessError",
            "message": detail[:2000],
        }
    try:
        return json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        return {
            "ok": False,
            "error_type": "CodeProcessError",
            "message": f"runner returned invalid JSON: {exc}; {completed.stdout[:500]}",
        }


class RDKitCodeSubmissionAdapter:
    arm = "rdkit_code"

    def submit(self, task: Task, context: AdapterContext) -> AdapterResult:
        raw_context, _editor, temporary = build_task_context(
            task,
            include_templates=False,
        )
        context_payload = _clean_parent_context(raw_context)
        calls: list[ModelCallTrace] = []
        tool_traces: list[ToolTrace] = []
        messages = _code_messages(context_payload)
        feedback: list[str] = []
        submission = Submission(
            outcome="failed",
            message="model did not produce a valid RDKit submission",
        )
        try:
            for correction in range(context.max_semantic_corrections + 1):
                try:
                    parsed = _request_json(
                        messages=messages,
                        context=context,
                        calls=calls,
                        prompt_version=f"{PROMPT_VERSION}-rdkit-code",
                        validator=_validate_code_response,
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
                        },
                    )

                if parsed.get("outcome") == "rejected":
                    submission = Submission(
                        outcome="rejected",
                        error_type=str(
                            parsed.get("error_type") or "ModelRejectedTask"
                        ),
                        message=str(parsed.get("message") or ""),
                    )
                    return AdapterResult(
                        submission=submission,
                        calls=calls,
                        tool_traces=tool_traces,
                        metadata={
                            "semantic_corrections": correction,
                            "feedback": feedback,
                        },
                    )

                code = str(parsed["code"])
                try:
                    execution = _run_rdkit_code(code)
                except subprocess.TimeoutExpired:
                    execution = {
                        "ok": False,
                        "error_type": "TimeoutExpired",
                        "message": "the RDKit code exceeded the 20 second limit",
                    }
                if execution.get("ok"):
                    structures = [
                        str(value) for value in execution.get("structures", [])
                    ]
                    valid = [
                        report.canonical_smiles
                        for smiles in structures
                        if (
                            (report := validate_smiles(smiles)).valid
                            and report.canonical_smiles is not None
                        )
                    ]
                    if valid:
                        submission = Submission(
                            outcome="structure",
                            structures=valid,
                            claimed_change=(
                                str(parsed["claimed_change"])
                                if parsed.get("claimed_change") is not None
                                else None
                            ),
                            metadata={"code": code},
                        )
                        tool_traces.append(
                            ToolTrace(
                                step=len(tool_traces) + 1,
                                action="rdkit_code",
                                arguments={"code": code},
                                status="candidate",
                                structures=valid,
                            )
                        )
                        return AdapterResult(
                            submission=submission,
                            calls=calls,
                            tool_traces=tool_traces,
                            metadata={
                                "semantic_corrections": correction,
                                "feedback": feedback,
                            },
                        )
                    execution = {
                        "ok": False,
                        "error_type": "InvalidStructureError",
                        "message": "result_smiles did not contain a supported structure",
                    }

                feedback.append(
                    f"{execution.get('error_type')}: {execution.get('message')}"
                )
                tool_traces.append(
                    ToolTrace(
                        step=len(tool_traces) + 1,
                        action="rdkit_code",
                        arguments={"code": code},
                        status="error",
                        error_type=str(execution.get("error_type")),
                        message=str(execution.get("message")),
                    )
                )
                if correction >= context.max_semantic_corrections:
                    break
                messages = [
                    *messages,
                    {"role": "assistant", "content": json.dumps(parsed)},
                    {
                        "role": "user",
                        "content": (
                            "CODE_FAILED: "
                            + feedback[-1]
                            + ". Return one corrected JSON object with executable "
                            "RDKit code or an explicit rejection."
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
                },
            )
        finally:
            temporary.cleanup()


def _generic_messages(context_payload: Mapping[str, Any]) -> list[dict[str, str]]:
    return [
        {
            "role": "system",
            "content": (
                "You are a computational molecular editor using conventional "
                "RDKit MCP tools. Choose one tool from the supplied catalog. "
                "Use rdkit_apply_smiles when you can express the requested edit "
                "directly as a complete SMILES. "
                "Return JSON only as "
                '{"action":"tool_name","arguments":{...}}. Use molecule, atom, '
                "and bond identifiers exactly as supplied. The tools return "
                "SMILES but do not provide MolHands candidate lineage or atomic "
                "batch semantics. Attempt the requested operation first. Only "
                "after an actual tool error may you return "
                '{"action":"reject","arguments":{"message":"..."}}.'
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


def _mcp_structured_result(result: Any) -> Any:
    if result.is_error:
        text = " ".join(
            getattr(item, "text", "") for item in (result.content or [])
        ).strip()
        raise RuntimeError(text or "MCP tool returned an error")
    if result.structured_content is not None:
        return result.structured_content
    if result.content:
        text = getattr(result.content[0], "text", "")
        return json.loads(text)
    raise RuntimeError("MCP tool returned no structured content")


class RDKitMCPSubmissionAdapter:
    arm = "rdkit_mcp"

    def submit(self, task: Task, context: AdapterContext) -> AdapterResult:
        generic = GenericChemistryMCP()
        raw_context, _editor, temporary = build_task_context(
            task,
            include_templates=False,
        )
        parent_context = []
        for parent in raw_context["parents"]:
            molecule_id = generic.register(parent["canonical_smiles"])
            parent_context.append(
                {
                    **{
                        key: value
                        for key, value in parent.items()
                        if key != "candidate_id"
                    },
                    "molecule_id": molecule_id,
                }
            )
        context_payload = {
            "instruction": task.instruction,
            "parents": parent_context,
            "tools": RDKIT_TOOL_ACTIONS,
        }
        calls: list[ModelCallTrace] = []
        tool_traces: list[ToolTrace] = []
        messages = _generic_messages(context_payload)
        feedback: list[str] = []
        submission = Submission(
            outcome="failed",
            message="model did not produce a successful RDKit tool call",
        )
        try:
            for correction in range(context.max_semantic_corrections + 1):
                try:
                    parsed = _request_json(
                        messages=messages,
                        context=context,
                        calls=calls,
                        prompt_version=f"{PROMPT_VERSION}-rdkit-mcp",
                        validator=_validate_generic_action,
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
                        },
                    )

                action = str(parsed["action"])
                arguments = actualize_index_keys(
                    task,
                    dict(parsed.get("arguments") or {}),
                )
                if action == "reject":
                    previous_errors = [
                        trace for trace in tool_traces if trace.status == "error"
                    ]
                    if not previous_errors:
                        feedback.append(
                            "reject requires a prior actual MCP tool error"
                        )
                        if correction >= context.max_semantic_corrections:
                            break
                        messages = [
                            *messages,
                            {"role": "assistant", "content": json.dumps(parsed)},
                            {
                                "role": "user",
                                "content": (
                                    "Call the requested RDKit tool before "
                                    "deciding that the operation is invalid."
                                ),
                            },
                        ]
                        continue
                    actual = previous_errors[-1]
                    submission = Submission(
                        outcome="rejected",
                        error_type=actual.error_type,
                        message=actual.message,
                    )
                    return AdapterResult(
                        submission=submission,
                        calls=calls,
                        tool_traces=tool_traces,
                        metadata={
                            "semantic_corrections": correction,
                            "feedback": feedback,
                        },
                    )

                try:
                    result = asyncio.run(
                        generic.server.call_tool(action, arguments)
                    )
                    payload = _mcp_structured_result(result)
                    if (
                        isinstance(payload, dict)
                        and set(payload) == {"result"}
                        and isinstance(payload["result"], list)
                    ):
                        payload = payload["result"]
                    if isinstance(payload, dict):
                        structures = [str(payload["smiles"])]
                    elif isinstance(payload, list):
                        structures = [
                            str(item["smiles"])
                            for item in payload
                            if isinstance(item, dict) and item.get("smiles")
                        ]
                    else:
                        raise TypeError("unexpected MCP result shape")
                    if not structures:
                        raise RuntimeError("MCP tool returned no structures")
                except (ToolError, RuntimeError, TypeError, ValueError) as exc:
                    message = str(exc)
                    nested_error = re.search(
                        r"(?P<type>[A-Za-z_][A-Za-z0-9_.]*Error):\s*"
                        r"(?P<message>.*)",
                        message,
                    )
                    if nested_error:
                        error_type = nested_error.group("type")
                        domain_message = nested_error.group("message")
                    else:
                        error_type = message.split(":", 1)[0]
                        domain_message = message
                    trace = ToolTrace(
                        step=len(tool_traces) + 1,
                        action=action,
                        arguments=arguments,
                        status="error",
                        error_type=error_type,
                        message=domain_message,
                    )
                    tool_traces.append(trace)
                    feedback.append(f"{error_type}: {domain_message}")
                    submission = Submission(
                        outcome="rejected",
                        error_type=error_type,
                        message=domain_message,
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
                                + ". Choose one corrected RDKit tool call."
                            ),
                        },
                    ]
                    continue

                trace = ToolTrace(
                    step=len(tool_traces) + 1,
                    action=action,
                    arguments=arguments,
                    status="candidate",
                    structures=structures,
                )
                tool_traces.append(trace)
                submission = Submission(
                    outcome="structure",
                    structures=structures,
                    metadata={"action": parsed},
                )
                return AdapterResult(
                    submission=submission,
                    calls=calls,
                    tool_traces=tool_traces,
                    metadata={
                        "semantic_corrections": correction,
                        "feedback": feedback,
                    },
                )
            return AdapterResult(
                submission=submission,
                calls=calls,
                tool_traces=tool_traces,
                metadata={
                    "semantic_corrections": context.max_semantic_corrections,
                    "feedback": feedback,
                },
            )
        finally:
            temporary.cleanup()


class MolHandsNoLineageSubmissionAdapter(MolHandsSubmissionAdapter):
    """Use scoped model handles while retaining the same internal records."""

    arm = "molhands_no_lineage"
    use_candidate_aliases = True


class TypedToolsSubmissionAdapter(MolHandsSubmissionAdapter):
    """Use scoped model handles and a neutral interface name."""

    arm = "typed_tools"
    use_candidate_aliases = True
    interface_name = "capability-matched typed chemistry tools"
    prompt_slug = "typed-tools"


class MolHandsUnguardedSubmissionAdapter(MolHandsSubmissionAdapter):
    """Expose the integrated tools while allowing unverified model-authored SMILES."""

    arm = "molhands_unguarded"
    allow_smiles_fallback = True


ADAPTERS: dict[str, Callable[[], ModelSubmissionAdapter]] = {
    "freeform": FreeformSubmissionAdapter,
    "checked": CheckedSubmissionAdapter,
    "rdkit_code": RDKitCodeSubmissionAdapter,
    "rdkit_mcp": RDKitMCPSubmissionAdapter,
    "typed_tools": TypedToolsSubmissionAdapter,
    "molhands": MolHandsSubmissionAdapter,
    "molhands_no_lineage": MolHandsNoLineageSubmissionAdapter,
    "molhands_unguarded": MolHandsUnguardedSubmissionAdapter,
}
