"""Typed records exchanged by MolHands' Python and MCP interfaces."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


def utc_now() -> str:
    return datetime.now(UTC).isoformat()


class ValidationReport(BaseModel):
    valid: bool
    canonical_smiles: str | None = None
    smiles_sha256: str | None = None
    inchi_key: str | None = None
    molecular_formula: str | None = None
    heavy_atoms: int | None = None
    total_atoms: int | None = None
    ring_count: int | None = None
    aromatic_ring_count: int | None = None
    stereocenter_count: int | None = None
    formal_charge: int | None = None
    single_component: bool = False
    messages: list[str] = Field(default_factory=list)


class CandidateRecord(BaseModel):
    candidate_id: str
    canonical_smiles: str
    smiles_sha256: str
    molecular_formula: str
    validation: ValidationReport
    operation: str
    backend: str
    backend_version: str | None = None
    parent_candidate_ids: list[str] = Field(default_factory=list)
    parameters: dict[str, Any] = Field(default_factory=dict)
    provenance: dict[str, Any] = Field(default_factory=dict)
    reference_only: bool = False
    created_at: str = Field(default_factory=utc_now)


class BatchRecord(BaseModel):
    batch_id: str
    candidate_ids: list[str]
    smiles_sha256: list[str]
    committed_at: str = Field(default_factory=utc_now)
    status: Literal["committed"] = "committed"


class BackendStatus(BaseModel):
    name: str
    available: bool
    version: str | None = None
    detail: str | None = None
    required: bool = False


class HealthReport(BaseModel):
    service: str = "MolHands"
    version: str
    profile: str
    ready: bool
    state_db: str
    crem_db: str
    template_library: str
    template_library_version: str
    template_count: int
    backends: list[BackendStatus]
