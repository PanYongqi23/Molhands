"""Typed schema for molecular edit benchmark tasks and submissions."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator

TaskFamily = Literal[
    "atom_edit",
    "bond_edit",
    "substructure_replace",
    "fused_ring",
    "fused_search",
    "reject",
]
Difficulty = Literal["easy", "medium", "hard"]
OracleKind = Literal["exact", "allowed", "reject"]
SubmissionOutcome = Literal["structure", "rejected", "failed"]
EvaluationStatus = Literal[
    "success",
    "valid_but_wrong",
    "invalid",
    "wrong_rejection",
    "rejection_mismatch",
    "failed",
]


class OracleSpec(BaseModel):
    kind: OracleKind
    expected_smiles: list[str] = Field(default_factory=list)
    expected_error_types: list[str] = Field(default_factory=list)
    expected_error_contains: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_oracle(self) -> OracleSpec:
        if self.kind in {"exact", "allowed"} and not self.expected_smiles:
            raise ValueError("structure oracles require expected_smiles")
        if self.kind == "reject" and not self.expected_error_types:
            raise ValueError("reject oracles require expected_error_types")
        return self


class Task(BaseModel):
    schema_version: Literal["molhands-edit-task.v1"] = "molhands-edit-task.v1"
    task_id: str
    family: TaskFamily
    difficulty: Difficulty
    split: Literal["dev", "test"] = "dev"
    instruction: str
    parent_smiles: list[str] = Field(default_factory=list)
    operation: str
    operation_arguments: dict[str, Any] = Field(default_factory=dict)
    oracle: OracleSpec
    tags: list[str] = Field(default_factory=list)
    source: str = "molhands-dev-generator-v1"


class Submission(BaseModel):
    outcome: SubmissionOutcome
    structures: list[str] = Field(default_factory=list)
    error_type: str | None = None
    message: str | None = None
    claimed_change: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class ModelUsage(BaseModel):
    input_tokens: int = 0
    output_tokens: int = 0
    cached_tokens: int = 0
    reasoning_tokens: int = 0

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


class ModelCallTrace(BaseModel):
    step: int
    purpose: Literal["submission", "schema_repair", "feedback"]
    prompt_version: str
    request_messages: list[dict[str, str]] = Field(default_factory=list)
    response_id: str | None = None
    response_text: str | None = None
    parsed_response: dict[str, Any] | None = None
    usage: ModelUsage = Field(default_factory=ModelUsage)
    latency_seconds: float = 0.0
    estimated_cost: float | None = None
    finish_reason: str | None = None
    error_type: str | None = None
    error_message: str | None = None


class ToolTrace(BaseModel):
    step: int
    action: str
    arguments: dict[str, Any] = Field(default_factory=dict)
    status: Literal["candidate", "rejected", "error"]
    candidate_ids: list[str] = Field(default_factory=list)
    structures: list[str] = Field(default_factory=list)
    error_type: str | None = None
    message: str | None = None


class EvaluationResult(BaseModel):
    task_id: str
    family: TaskFamily
    baseline: str
    semantic_success: bool
    status: EvaluationStatus
    canonical_structures: list[str] = Field(default_factory=list)
    detail: str | None = None


class ModelRunRecord(BaseModel):
    task_id: str
    family: TaskFamily
    model: str
    arm: Literal["freeform", "checked", "molhands"]
    seed: int
    submission: Submission
    evaluation: EvaluationResult
    calls: list[ModelCallTrace] = Field(default_factory=list)
    tool_traces: list[ToolTrace] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)
