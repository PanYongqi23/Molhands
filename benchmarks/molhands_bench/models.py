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


class EvaluationResult(BaseModel):
    task_id: str
    family: TaskFamily
    baseline: str
    semantic_success: bool
    status: EvaluationStatus
    canonical_structures: list[str] = Field(default_factory=list)
    detail: str | None = None
