"""Curated aromatic templates and bounded fused-ring construction."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from importlib.resources import files
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field
from rdkit import Chem

from .backends.molcano_backend import MolcanoBackend
from .chemistry import canonicalize, parse_molecule, smiles_sha256, validate_smiles
from .errors import InvalidStructureError, MolHandsError


class FusionEdge(BaseModel):
    edge_id: str
    atom_indices: list[int]
    atoms: list[str]
    bond_ring_membership: int
    anchor_hydrogens: list[int]


class FragmentTemplate(BaseModel):
    template_id: str
    name: str
    smiles: str
    kind: str
    tags: list[str] = Field(default_factory=list)
    heavy_atoms: int
    ring_count: int
    aromatic_ring_count: int
    fusion_edges: list[FusionEdge]


@dataclass
class _SearchNode:
    smiles: str
    path: list[dict[str, Any]] = field(default_factory=list)


def _ring_membership(molecule: Chem.Mol) -> dict[int, int]:
    membership: dict[int, int] = {}
    for ring in molecule.GetRingInfo().BondRings():
        for bond_index in ring:
            membership[bond_index] = membership.get(bond_index, 0) + 1
    return membership


def _fusion_edges(molecule: Chem.Mol) -> list[FusionEdge]:
    membership = _ring_membership(molecule)
    edges: list[FusionEdge] = []
    for bond in molecule.GetBonds():
        begin = bond.GetBeginAtom()
        end = bond.GetEndAtom()
        if not bond.GetIsAromatic() or membership.get(bond.GetIdx()) is None:
            continue
        if begin.GetSymbol() not in {"C", "N"} or end.GetSymbol() not in {"C", "N"}:
            continue
        atom_indices = sorted([begin.GetIdx(), end.GetIdx()])
        atoms_by_index = {
            begin.GetIdx(): begin.GetSymbol(),
            end.GetIdx(): end.GetSymbol(),
        }
        hydrogens_by_index = {
            begin.GetIdx(): begin.GetTotalNumHs(),
            end.GetIdx(): end.GetTotalNumHs(),
        }
        edges.append(
            FusionEdge(
                edge_id=f"edge_{atom_indices[0]}_{atom_indices[1]}",
                atom_indices=atom_indices,
                atoms=[atoms_by_index[index] for index in atom_indices],
                bond_ring_membership=membership.get(bond.GetIdx(), 1),
                anchor_hydrogens=[
                    hydrogens_by_index[index] for index in atom_indices
                ],
            )
        )
    return edges


def tagged_fragment(
    smiles: str,
    edge: FusionEdge,
    *,
    reverse: bool = False,
) -> str:
    molecule = Chem.RWMol(parse_molecule(smiles))
    atom_indices = list(reversed(edge.atom_indices)) if reverse else edge.atom_indices
    for map_number, atom_index in enumerate(atom_indices, start=1):
        atom = molecule.GetAtomWithIdx(atom_index)
        if atom.GetSymbol() not in {"C", "N"}:
            raise InvalidStructureError(
                f"edge {edge.edge_id} contains unsupported anchor atom {atom.GetSymbol()}"
            )
        atom.SetAtomMapNum(map_number)
        atom.SetNumExplicitHs(0)
        atom.SetNoImplicit(True)
    tagged = canonicalize(molecule.GetMol())
    if Chem.MolFromSmarts(tagged) is None:
        raise InvalidStructureError(
            f"could not create MOLCANO junction notation for edge {edge.edge_id}"
        )
    return tagged


def _require_sp2_ring_atoms(smiles: str) -> None:
    molecule = parse_molecule(smiles)
    for atom in molecule.GetAtoms():
        if atom.IsInRing() and atom.GetHybridization() != Chem.HybridizationType.SP2:
            raise InvalidStructureError(
                "fusion produced a saturated ring atom; the fused core must remain "
                "aromatic or conjugated sp2"
            )


class FragmentTemplateRegistry:
    """Versioned template library plus edge-aware MOLCANO translation."""

    def __init__(self, source: str | Path | None = None):
        self.source = (
            Path(source)
            if source is not None
            else Path(str(files("molhands").joinpath("data/aromatic_templates.json")))
        )
        try:
            payload = json.loads(self.source.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise InvalidStructureError(
                f"could not load fragment template library: {self.source}: {exc}"
            ) from exc
        self.version = str(payload.get("version") or "unknown")
        self.license = str(payload.get("license") or "unknown")
        self._templates: dict[str, FragmentTemplate] = {}
        self._edge_cache: dict[str, list[tuple[FusionEdge, str]]] = {}
        seen_structures: set[str] = set()
        for raw in payload.get("templates") or []:
            template = self._build_template(raw)
            if template.template_id in self._templates:
                raise InvalidStructureError(
                    f"duplicate fragment template ID: {template.template_id}"
                )
            if template.smiles in seen_structures:
                raise InvalidStructureError(
                    f"duplicate fragment template structure: {template.template_id}"
                )
            seen_structures.add(template.smiles)
            self._templates[template.template_id] = template
        if not self._templates:
            raise InvalidStructureError("fragment template library is empty")

    @staticmethod
    def _build_template(raw: dict[str, Any]) -> FragmentTemplate:
        template_id = str(raw.get("template_id") or "").strip()
        if not template_id:
            raise InvalidStructureError("fragment template is missing template_id")
        molecule = parse_molecule(str(raw.get("smiles") or ""))
        canonical = canonicalize(molecule)
        canonical_molecule = parse_molecule(canonical)
        validation = validate_smiles(canonical)
        if not validation.valid or not validation.aromatic_ring_count:
            raise InvalidStructureError(
                f"fragment template {template_id} is not a valid aromatic structure"
            )
        if validation.ring_count != validation.aromatic_ring_count:
            raise InvalidStructureError(
                f"fragment template {template_id} must contain aromatic rings only"
            )
        edges = _fusion_edges(canonical_molecule)
        return FragmentTemplate(
            template_id=template_id,
            name=str(raw.get("name") or template_id),
            smiles=canonical,
            kind=str(raw.get("kind") or "aromatic"),
            tags=[str(tag) for tag in raw.get("tags") or []],
            heavy_atoms=canonical_molecule.GetNumHeavyAtoms(),
            ring_count=canonical_molecule.GetRingInfo().NumRings(),
            aromatic_ring_count=validation.aromatic_ring_count or 0,
            fusion_edges=edges,
        )

    def __len__(self) -> int:
        return len(self._templates)

    def get(self, template_id: str) -> FragmentTemplate:
        try:
            return self._templates[template_id]
        except KeyError as exc:
            raise InvalidStructureError(
                f"unknown fragment template: {template_id}"
            ) from exc

    def list(
        self,
        *,
        query: str = "",
        kind: str | None = None,
        limit: int = 100,
    ) -> list[FragmentTemplate]:
        query_lower = query.casefold().strip()
        values = []
        for template in self._templates.values():
            if kind and template.kind != kind:
                continue
            searchable = " ".join(
                [template.template_id, template.name, *template.tags]
            ).casefold()
            if query_lower and query_lower not in searchable:
                continue
            values.append(template)
            if len(values) >= limit:
                break
        return values

    def unique_fusion_edges(self, smiles: str) -> list[tuple[FusionEdge, str]]:
        molecule = parse_molecule(smiles)
        canonical = canonicalize(molecule)
        if canonical in self._edge_cache:
            return list(self._edge_cache[canonical])
        canonical_molecule = parse_molecule(canonical)
        output: list[tuple[FusionEdge, str]] = []
        seen: set[str] = set()
        for edge in _fusion_edges(canonical_molecule):
            tagged = tagged_fragment(canonical, edge)
            if tagged in seen:
                continue
            seen.add(tagged)
            output.append((edge, tagged))
        self._edge_cache[canonical] = list(output)
        return output

    def fuse_pair(
        self,
        backend: MolcanoBackend,
        candidate_smiles: str,
        candidate_edge: FusionEdge,
        template: FragmentTemplate,
        template_edge: FusionEdge,
        *,
        max_attempts: int = 12,
    ) -> tuple[str, dict[str, Any]]:
        if sorted(candidate_edge.atoms) != sorted(template_edge.atoms):
            raise InvalidStructureError(
                "fusion edges have incompatible anchor atom types: "
                f"{candidate_edge.atoms} vs {template_edge.atoms}"
            )
        candidate_fragment = tagged_fragment(candidate_smiles, candidate_edge)
        failures: list[str] = []
        for reverse, orientation in ((False, "same"), (True, "reversed")):
            template_fragment = tagged_fragment(
                template.smiles,
                template_edge,
                reverse=reverse,
            )
            try:
                assembled, provenance = backend.fuse(
                    [candidate_fragment, template_fragment],
                    max_attempts=max_attempts,
                )
            except MolHandsError as exc:
                failures.append(f"{orientation}: {exc}")
                continue
            provenance.update(
                {
                    "template_library_version": self.version,
                    "candidate_edge_id": candidate_edge.edge_id,
                    "extension_template_id": template.template_id,
                    "extension_edge_id": template_edge.edge_id,
                    "template_edge_orientation": orientation,
                }
            )
            _require_sp2_ring_atoms(assembled)
            return assembled, provenance
        raise InvalidStructureError(
            "could not produce a valid fusion for the selected edges; "
            + " | ".join(failures)
        )

    def search_fused_cores(
        self,
        backend: MolcanoBackend,
        *,
        seed_smiles: str,
        template_ids: list[str] | None = None,
        min_rings: int = 2,
        max_rings: int = 3,
        max_results: int = 10,
        beam_width: int = 24,
        max_heavy_atoms: int = 80,
        aromatic_only: bool = False,
        max_expansions: int = 20_000,
    ) -> list[tuple[str, dict[str, Any]]]:
        seed = canonicalize(parse_molecule(seed_smiles))
        seed_validation = validate_smiles(seed)
        if not seed_validation.valid:
            raise InvalidStructureError("; ".join(seed_validation.messages))
        if seed_validation.ring_count is None:
            raise InvalidStructureError("seed structure has no ring count")
        if min_rings > max_rings:
            raise InvalidStructureError("min_rings cannot exceed max_rings")
        if int(seed_validation.ring_count) > max_rings:
            raise InvalidStructureError(
                "seed ring count exceeds max_rings; increase max_rings"
            )

        templates = (
            [self.get(template_id) for template_id in template_ids]
            if template_ids
            else self.list(limit=len(self))
        )
        if not templates:
            raise InvalidStructureError("no extension templates were selected")

        frontier = [_SearchNode(smiles=seed)]
        seen = {smiles_sha256(seed)}
        results: list[tuple[str, dict[str, Any]]] = []
        expansions = 0
        while frontier and expansions < max_expansions and len(results) < max_results:
            next_frontier: list[_SearchNode] = []
            for node in frontier:
                node_validation = validate_smiles(node.smiles)
                node_rings = int(node_validation.ring_count or 0)
                if node_rings >= max_rings:
                    continue
                current_edges = self.unique_fusion_edges(node.smiles)
                for template in templates:
                    template_edges = self.unique_fusion_edges(template.smiles)
                    for current_edge, _ in current_edges:
                        for template_edge, _ in template_edges:
                            if expansions >= max_expansions:
                                break
                            expansions += 1
                            try:
                                assembled, provenance = self.fuse_pair(
                                    backend,
                                    node.smiles,
                                    current_edge,
                                    template,
                                    template_edge,
                                    max_attempts=12,
                                )
                            except (MolHandsError, RuntimeError, ValueError):
                                continue
                            validation = validate_smiles(assembled)
                            if not validation.valid or validation.smiles_sha256 is None:
                                continue
                            if validation.ring_count is None or validation.ring_count <= node_rings:
                                continue
                            if validation.ring_count > max_rings:
                                continue
                            molecule = parse_molecule(assembled)
                            ring_atoms = [
                                atom for atom in molecule.GetAtoms() if atom.IsInRing()
                            ]
                            if not ring_atoms or any(
                                not atom.IsInRing() for atom in molecule.GetAtoms()
                            ):
                                continue
                            if any(
                                atom.GetHybridization()
                                != Chem.HybridizationType.SP2
                                for atom in ring_atoms
                            ):
                                continue
                            if (
                                aromatic_only
                                and validation.ring_count
                                != validation.aromatic_ring_count
                            ):
                                continue
                            if (validation.heavy_atoms or 0) > max_heavy_atoms:
                                continue
                            if validation.smiles_sha256 in seen:
                                continue
                            seen.add(validation.smiles_sha256)
                            path = node.path + [
                                {
                                    "candidate_edge_id": current_edge.edge_id,
                                    "template_id": template.template_id,
                                    "template_edge_id": template_edge.edge_id,
                                }
                            ]
                            next_frontier.append(
                                _SearchNode(smiles=assembled, path=path)
                            )
                            if int(validation.ring_count) >= min_rings:
                                provenance.update(
                                    {
                                        "assembly": "shared_atom_map_overlap",
                                        "search_path": path,
                                        "template_library_version": self.version,
                                    }
                                )
                                results.append((assembled, provenance))
                                if len(results) >= max_results:
                                    break
                        if expansions >= max_expansions or len(results) >= max_results:
                            break
                    if expansions >= max_expansions or len(results) >= max_results:
                        break
                if expansions >= max_expansions or len(results) >= max_results:
                    break

            next_frontier.sort(
                key=lambda item: (
                    validate_smiles(item.smiles).heavy_atoms or 0,
                    item.smiles,
                )
            )
            frontier = next_frontier[:beam_width]
            if not frontier:
                break
        return results
