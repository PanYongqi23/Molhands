"""MCP interface for MolHands.

The MCP server is intentionally thin. All chemistry, validation, provenance, and
transactional batch behavior live in ``molhands.editor``.
"""

from __future__ import annotations

import os
from typing import Literal

from mcp.server.mcpserver import MCPServer

from . import __version__
from .editor import MolHands
from .models import BatchRecord, CandidateRecord, HealthReport

mcp = MCPServer(
    name="MolHands",
    title="MolHands",
    version=__version__,
    description="Reliable molecular structure operations for AI agents.",
    instructions=(
        "Use MolHands operations to create molecular candidates. Never treat a "
        "model-authored SMILES as a verified formal proposal. Select a verified "
        "candidate_id and commit the final batch through molhands_commit_batch."
    ),
)

_editor: MolHands | None = None


def _get_editor() -> MolHands:
    global _editor
    if _editor is None:
        _editor = MolHands()
    return _editor


@mcp.tool()
def molhands_health() -> HealthReport:
    """Check available chemistry backends and readiness."""
    return _get_editor().health()


@mcp.tool()
def molhands_register_reference(smiles: str, label: str = "reference") -> CandidateRecord:
    """Register a known molecule as a reference, not as a proposable candidate."""
    return _get_editor().register_reference(smiles, label=label)


@mcp.tool()
def molhands_inspect_candidate(candidate_id: str) -> dict:
    """Return a candidate's verified structure, provenance, and descriptors."""
    return _get_editor().inspect_candidate(candidate_id)


@mcp.tool()
def molhands_compare_candidates(
    parent_candidate_id: str,
    child_candidate_id: str,
) -> dict:
    """Compare two verified candidates with a deterministic graph-level diff."""
    return _get_editor().compare_candidates(parent_candidate_id, child_candidate_id)


@mcp.tool()
def molhands_list_candidates(
    limit: int = 50,
    include_references: bool = True,
) -> list[CandidateRecord]:
    """List recent candidates in the active workspace."""
    return _get_editor().list_candidates(
        limit=limit,
        include_references=include_references,
    )


@mcp.tool()
def molhands_replace_substructure(
    candidate_id: str,
    old_smarts: str,
    new_fragment_smiles: str,
    replace_all: bool = False,
    limit: int = 10,
) -> list[CandidateRecord]:
    """Replace a SMARTS-matched substructure using a deterministic RDKit edit."""
    return _get_editor().replace_substructure(
        candidate_id,
        old_smarts=old_smarts,
        new_fragment_smiles=new_fragment_smiles,
        replace_all=replace_all,
        limit=limit,
    )


@mcp.tool()
def molhands_mutate_atom(
    candidate_id: str,
    atom_index: int,
    new_element: str,
) -> CandidateRecord:
    """Change one atom's element at a zero-based atom index."""
    return _get_editor().mutate_atom(
        candidate_id,
        atom_index=atom_index,
        new_element=new_element,
    )


@mcp.tool()
def molhands_change_bond(
    candidate_id: str,
    begin_atom_index: int,
    end_atom_index: int,
    order: Literal["single", "double", "triple", "aromatic"],
) -> CandidateRecord:
    """Change an existing bond's order between two zero-based atom indices."""
    return _get_editor().change_bond(
        candidate_id,
        begin_atom_index=begin_atom_index,
        end_atom_index=end_atom_index,
        order=order,
    )


@mcp.tool()
def molhands_mutate_fragment(
    candidate_id: str,
    limit: int = 5,
    seed: int | None = None,
    max_size: int = 10,
) -> list[CandidateRecord]:
    """Generate fragment replacements with CReM."""
    return _get_editor().mutate_fragment(
        candidate_id,
        limit=limit,
        seed=seed,
        max_size=max_size,
    )


@mcp.tool()
def molhands_grow_fragment(
    candidate_id: str,
    limit: int = 5,
    seed: int | None = None,
    max_atoms: int = 4,
) -> list[CandidateRecord]:
    """Grow a candidate with fragments from the CReM database."""
    return _get_editor().grow_fragment(
        candidate_id,
        limit=limit,
        seed=seed,
        max_atoms=max_atoms,
    )


@mcp.tool()
def molhands_link_fragments(
    left_candidate_id: str,
    right_candidate_id: str,
    limit: int = 5,
    seed: int | None = None,
    max_atoms: int = 4,
) -> list[CandidateRecord]:
    """Link two candidates through a CReM fragment."""
    return _get_editor().link_candidates(
        left_candidate_id,
        right_candidate_id,
        limit=limit,
        seed=seed,
        max_atoms=max_atoms,
    )


@mcp.tool()
def molhands_make_cycle(
    candidate_id: str,
    limit: int = 5,
    seed: int | None = None,
    ring_size_min: int = 5,
    ring_size_max: int = 7,
) -> list[CandidateRecord]:
    """Create ring closures with CReM."""
    return _get_editor().make_cycle(
        candidate_id,
        limit=limit,
        seed=seed,
        ring_size_min=ring_size_min,
        ring_size_max=ring_size_max,
    )


@mcp.tool()
def molhands_decompose_structure(candidate_id: str) -> list[str]:
    """Decompose a candidate into MOLCANO fragments with junction tags."""
    return _get_editor().decompose_structure(candidate_id)


@mcp.tool()
def molhands_fuse_fragments(
    fragments: list[str],
    parent_candidate_ids: list[str] | None = None,
    max_attempts: int = 50,
) -> CandidateRecord:
    """Assemble fragments into one structure by MOLCANO shared-atom fusion."""
    return _get_editor().fuse_fragments(
        fragments,
        parent_candidate_ids=parent_candidate_ids,
        max_attempts=max_attempts,
    )


@mcp.tool()
def molhands_commit_batch(candidate_ids: list[str]) -> BatchRecord:
    """Atomically validate and commit a formal candidate batch."""
    return _get_editor().commit_batch(candidate_ids)


@mcp.tool()
def molhands_list_batches(limit: int = 20) -> list[BatchRecord]:
    """List committed candidate batches."""
    return _get_editor().list_batches(limit=limit)


def main() -> None:
    transport = os.environ.get("MOLHANDS_MCP_TRANSPORT", "stdio")
    if transport not in {"stdio", "sse", "streamable-http"}:
        raise SystemExit("MOLHANDS_MCP_TRANSPORT must be stdio, sse, or streamable-http")
    mcp.run(transport=transport)  # type: ignore[arg-type]


if __name__ == "__main__":
    main()
