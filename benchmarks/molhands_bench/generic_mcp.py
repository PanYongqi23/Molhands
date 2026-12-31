"""A deliberately generic RDKit MCP control for benchmark comparisons.

This tool surface operates on registered SMILES without candidate lineage,
provenance, stable fusion-edge identifiers, or MolHands batch semantics. Its
purpose is to measure how far a conventional chemistry-tool workflow gets on
the same tasks while keeping the chemistry backend comparable. It deliberately
reuses MolHands' RDKit helper functions for the three local operations so that
the benchmark isolates the agent-facing contract rather than a second
implementation of atom, bond, and replacement chemistry.
"""

from __future__ import annotations

import hashlib
from functools import wraps
from typing import Any

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from molhands.chemistry import (
    change_bond,
    mutate_atom,
    replace_substructure,
    validate_smiles,
)
from molhands.errors import MolHandsError


class GenericChemistryMCP:
    def __init__(self) -> None:
        self.server = MCPServer(
            name="rdkit-generic-benchmark-tools",
            title="Generic RDKit benchmark tools",
            version="0.1.0",
            description="Conventional stateful RDKit editing tools.",
        )
        self._molecules: dict[str, str] = {}
        self._register_tools()

    def _molecule_id(self, smiles: str) -> str:
        digest = hashlib.sha256(smiles.encode("utf-8")).hexdigest()[:20]
        return f"molecule-{digest}"

    def register(self, smiles: str) -> str:
        report = validate_smiles(smiles)
        if not report.valid or report.canonical_smiles is None:
            raise ValueError("; ".join(report.messages) or "invalid structure")
        molecule_id = self._molecule_id(report.canonical_smiles)
        self._molecules[molecule_id] = report.canonical_smiles
        return molecule_id

    def smiles(self, molecule_id: str) -> str:
        try:
            return self._molecules[molecule_id]
        except KeyError as exc:
            raise ValueError(f"unknown molecule_id: {molecule_id}") from exc

    def _result(self, smiles: str, action: str) -> dict[str, Any]:
        report = validate_smiles(smiles)
        if not report.valid or report.canonical_smiles is None:
            raise ValueError("; ".join(report.messages) or "invalid structure")
        self._molecules[self._molecule_id(report.canonical_smiles)] = (
            report.canonical_smiles
        )
        return {
            "smiles": report.canonical_smiles,
            "molecular_formula": report.molecular_formula,
            "heavy_atoms": report.heavy_atoms,
            "action": action,
        }

    def _wrap(self, function):
        @wraps(function)
        def wrapped(*args, **kwargs):
            try:
                return function(*args, **kwargs)
            except (MolHandsError, ValueError) as exc:
                raise ToolError(f"{type(exc).__name__}: {exc}") from exc

        return self.server.tool()(wrapped)

    def _register_tools(self) -> None:
        @self._wrap
        def rdkit_apply_smiles(smiles: str) -> dict[str, Any]:
            """Validate and register a model-authored complete SMILES."""

            return self._result(smiles, "rdkit_apply_smiles")

        @self._wrap
        def rdkit_inspect_molecule(molecule_id: str) -> dict[str, Any]:
            """Return the canonical SMILES, atoms, and bonds for a molecule."""

            from molhands.chemistry import parse_molecule, structural_inventory

            smiles = self.smiles(molecule_id)
            molecule = parse_molecule(smiles)
            return {
                "molecule_id": molecule_id,
                "smiles": smiles,
                "molecular_formula": validate_smiles(smiles).molecular_formula,
                "heavy_atoms": molecule.GetNumHeavyAtoms(),
                **structural_inventory(smiles),
            }

        @self._wrap
        def rdkit_mutate_atom(
            molecule_id: str,
            atom_index: int,
            new_element: str,
        ) -> dict[str, Any]:
            """Change one atom element at a zero-based RDKit atom index."""

            output, _provenance = mutate_atom(
                self.smiles(molecule_id),
                atom_index,
                new_element,
            )
            return self._result(output, "rdkit_mutate_atom")

        @self._wrap
        def rdkit_change_bond(
            molecule_id: str,
            begin_atom_index: int,
            end_atom_index: int,
            order: str,
        ) -> dict[str, Any]:
            """Change an existing bond order between two RDKit atom indices."""

            output, _provenance = change_bond(
                self.smiles(molecule_id),
                begin_atom_index,
                end_atom_index,
                order,
            )
            return self._result(output, "rdkit_change_bond")

        @self._wrap
        def rdkit_replace_substructure(
            molecule_id: str,
            old_smarts: str,
            new_fragment_smiles: str,
            replace_all: bool = False,
            limit: int = 10,
            old_attachment_atom_index: int | None = None,
            new_attachment_atom_index: int | None = None,
        ) -> list[dict[str, Any]]:
            """Replace SMARTS matches and return one or more valid SMILES."""

            products = replace_substructure(
                self.smiles(molecule_id),
                old_smarts,
                new_fragment_smiles,
                replace_all=replace_all,
                max_results=limit,
                old_attachment_atom_index=old_attachment_atom_index,
                new_attachment_atom_index=new_attachment_atom_index,
            )
            return [
                self._result(output, "rdkit_replace_substructure")
                for output, _provenance in products
            ]
