"""Agent-facing MolHands operation layer."""

from __future__ import annotations

import os
from importlib.metadata import PackageNotFoundError, version
from importlib.resources import files
from pathlib import Path
from typing import Any

from .backends.crem_backend import CremBackend
from .backends.molcano_backend import MolcanoBackend
from .chemistry import (
    change_bond,
    clear_atom_stereocenter,
    descriptor_summary,
    invert_atom_stereocenter,
    molecule_diff,
    mutate_atom,
    rdkit_version,
    replace_substructure,
    set_atom_stereocenter,
    structural_inventory,
    validate_smiles,
)
from .config import resolve_crem_database, resolve_state_dir
from .errors import (
    BackendUnavailableError,
    DuplicateCandidateError,
    InvalidStructureError,
    OperationFailedError,
)
from .models import BackendStatus, BatchRecord, CandidateRecord, HealthReport
from .store import CandidateStore, record_candidate
from .templates import FragmentTemplate, FragmentTemplateRegistry


def _package_version(name: str) -> str | None:
    try:
        return version(name)
    except PackageNotFoundError:
        return None


def _bounded_int(value: int, *, name: str, minimum: int, maximum: int) -> int:
    if not minimum <= value <= maximum:
        raise InvalidStructureError(
            f"{name} must be between {minimum} and {maximum}"
        )
    return value


class MolHands:
    """Stateful editor used by one agent workflow or research session."""

    def __init__(
        self,
        *,
        profile: str | None = None,
        state_dir: str | Path | None = None,
        crem_db: str | Path | None = None,
        fragment_source: str | Path | None = None,
        template_source: str | Path | None = None,
        enforce_profile: bool = True,
    ):
        self.profile = (profile or os.environ.get("MOLHANDS_PROFILE") or "general").lower()
        if self.profile not in {"general", "chance"}:
            raise ValueError("MOLHANDS_PROFILE must be 'general' or 'chance'")

        root = resolve_state_dir(state_dir)
        root.mkdir(parents=True, exist_ok=True)
        self.state_dir = root
        self.crem_db = resolve_crem_database(
            profile=self.profile,
            state_dir=root,
            explicit=crem_db,
        )

        source = fragment_source or os.environ.get("MOLHANDS_FRAGMENT_SOURCE")
        if source:
            self.fragment_source = Path(source).resolve()
        else:
            self.fragment_source = Path(
                str(files("molhands").joinpath("data/seed_fragments.smi"))
            )

        self.store = CandidateStore(root / "candidates.db")
        self.molcano = MolcanoBackend(required=self.profile == "chance")
        template_path = template_source or os.environ.get("MOLHANDS_TEMPLATE_SOURCE")
        self.templates = FragmentTemplateRegistry(template_path)
        self.crem = CremBackend(
            self.crem_db,
            fragment_source=self.fragment_source,
            required=self.profile == "chance",
        )

        if enforce_profile:
            self._enforce_profile()

    def _enforce_profile(self) -> None:
        unavailable = [
            backend.name
            for backend in (self.molcano.status(), self.crem.status())
            if backend.required and not backend.available
        ]
        if unavailable:
            raise BackendUnavailableError(
                "The CHANCE profile requires these unavailable backends: "
                + ", ".join(unavailable)
                + ". Install MOLCANO and configure a CReM fragment database."
            )

    def health(self) -> HealthReport:
        backends = [
            BackendStatus(
                name="rdkit",
                available=True,
                version=rdkit_version(),
                detail="canonicalization, descriptors, graph edits, validation",
                required=True,
            ),
            self.crem.status(),
            self.molcano.status(),
        ]
        return HealthReport(
            version=_package_version("molhands") or "0.2.0.dev0",
            profile=self.profile,
            ready=all(item.available for item in backends if item.required or item.name == "rdkit"),
            state_db=str(self.store.path),
            crem_db=str(self.crem_db),
            template_library=str(self.templates.source),
            template_library_version=self.templates.version,
            template_count=len(self.templates),
            backends=backends,
        )

    def register_reference(
        self,
        smiles: str,
        *,
        label: str = "reference",
    ) -> CandidateRecord:
        validation = validate_smiles(smiles)
        if not validation.valid:
            raise InvalidStructureError("; ".join(validation.messages))
        existing = self.store.find_by_hash(validation.smiles_sha256 or "")
        if existing is not None:
            if existing.reference_only:
                return existing
            raise DuplicateCandidateError(
                "structure already exists as a non-reference candidate",
                existing_candidate_id=existing.candidate_id,
            )
        record = record_candidate(
            canonical_smiles=validation.canonical_smiles or smiles,
            operation="register_reference",
            backend="rdkit",
            backend_version=rdkit_version(),
            parameters={},
            provenance={"label": label, "role": "research_reference"},
            reference_only=True,
        )
        return self.store.add(record)

    def inspect_candidate(self, candidate_id: str) -> dict[str, Any]:
        record = self.store.get(candidate_id)
        return {
            "candidate": record.model_dump(mode="json"),
            "descriptors": descriptor_summary(record.canonical_smiles),
            "structure": structural_inventory(record.canonical_smiles),
            "fusion_edges": [
                edge.model_dump(mode="json")
                for edge, _ in self.templates.unique_fusion_edges(
                    record.canonical_smiles
                )
            ],
        }

    def compare_candidates(self, parent_candidate_id: str, child_candidate_id: str) -> dict[str, Any]:
        parent = self.store.get(parent_candidate_id)
        child = self.store.get(child_candidate_id)
        return molecule_diff(parent.canonical_smiles, child.canonical_smiles)

    def list_candidates(
        self,
        *,
        limit: int = 50,
        include_references: bool = True,
    ) -> list[CandidateRecord]:
        return self.store.list(limit=limit, include_references=include_references)

    def _add_generated(
        self,
        *,
        generated: list[tuple[str, dict[str, Any]]],
        operation: str,
        backend: str,
        backend_version: str | None,
        parent_candidate_ids: list[str],
        parameters: dict[str, Any],
    ) -> list[CandidateRecord]:
        records: list[CandidateRecord] = []
        invalid_messages: list[str] = []
        duplicate_count = 0
        for smiles, provenance in generated:
            validation = validate_smiles(smiles)
            if not validation.valid:
                invalid_messages.extend(validation.messages)
                continue
            record = record_candidate(
                canonical_smiles=validation.canonical_smiles or smiles,
                operation=operation,
                backend=backend,
                backend_version=backend_version,
                parent_candidate_ids=parent_candidate_ids,
                parameters=parameters,
                provenance=provenance,
            )
            try:
                records.append(self.store.add(record))
            except DuplicateCandidateError:
                duplicate_count += 1
                continue
        if not records:
            details = []
            if invalid_messages:
                details.append(
                    "validation rejected generated structures: "
                    + "; ".join(dict.fromkeys(invalid_messages))
                )
            if duplicate_count:
                details.append(
                    f"{duplicate_count} generated structure(s) were duplicates"
                )
            message = (
                "backend output contained no new, valid, non-duplicate candidate"
            )
            if details:
                message += "; " + "; ".join(details)
            if operation == "replace_substructure":
                replacement = parameters.get("new_fragment_smiles")
                message += (
                    f". new_fragment_smiles={replacement!r}; use a connected "
                    "replacement fragment with valid attachment valence and no "
                    "unpaired electrons. For a neutral element replacement, use "
                    "the ordinary unbracketed SMILES symbol, for example N "
                    "instead of [N] (a radical); use [NH2] only for an explicit "
                    "amino fragment."
                )
            raise OperationFailedError(message)
        return records

    def mutate_fragment(
        self,
        candidate_id: str,
        *,
        limit: int = 5,
        seed: int | None = None,
        max_size: int = 10,
    ) -> list[CandidateRecord]:
        _bounded_int(limit, name="limit", minimum=1, maximum=100)
        _bounded_int(max_size, name="max_size", minimum=0, maximum=40)
        parent = self.store.get(candidate_id)
        generated = self.crem.mutate(
            parent.canonical_smiles,
            limit=limit,
            seed=seed,
            max_size=max_size,
        )
        return self._add_generated(
            generated=generated,
            operation="mutate_fragment",
            backend=self.crem.name,
            backend_version=self.crem.version,
            parent_candidate_ids=[candidate_id],
            parameters={"limit": limit, "seed": seed, "max_size": max_size},
        )

    def grow_fragment(
        self,
        candidate_id: str,
        *,
        limit: int = 5,
        seed: int | None = None,
        max_atoms: int = 4,
    ) -> list[CandidateRecord]:
        _bounded_int(limit, name="limit", minimum=1, maximum=100)
        _bounded_int(max_atoms, name="max_atoms", minimum=1, maximum=20)
        parent = self.store.get(candidate_id)
        generated = self.crem.grow(
            parent.canonical_smiles,
            limit=limit,
            seed=seed,
            max_atoms=max_atoms,
        )
        return self._add_generated(
            generated=generated,
            operation="grow_fragment",
            backend=self.crem.name,
            backend_version=self.crem.version,
            parent_candidate_ids=[candidate_id],
            parameters={"limit": limit, "seed": seed, "max_atoms": max_atoms},
        )

    def link_candidates(
        self,
        left_candidate_id: str,
        right_candidate_id: str,
        *,
        limit: int = 5,
        seed: int | None = None,
        max_atoms: int = 4,
    ) -> list[CandidateRecord]:
        _bounded_int(limit, name="limit", minimum=1, maximum=100)
        _bounded_int(max_atoms, name="max_atoms", minimum=1, maximum=20)
        left = self.store.get(left_candidate_id)
        right = self.store.get(right_candidate_id)
        generated = self.crem.link(
            left.canonical_smiles,
            right.canonical_smiles,
            limit=limit,
            seed=seed,
            max_atoms=max_atoms,
        )
        return self._add_generated(
            generated=generated,
            operation="link_fragments",
            backend=self.crem.name,
            backend_version=self.crem.version,
            parent_candidate_ids=[left_candidate_id, right_candidate_id],
            parameters={"limit": limit, "seed": seed, "max_atoms": max_atoms},
        )

    def make_cycle(
        self,
        candidate_id: str,
        *,
        limit: int = 5,
        seed: int | None = None,
        ring_size_min: int = 5,
        ring_size_max: int = 7,
    ) -> list[CandidateRecord]:
        _bounded_int(limit, name="limit", minimum=1, maximum=100)
        _bounded_int(ring_size_min, name="ring_size_min", minimum=3, maximum=20)
        _bounded_int(ring_size_max, name="ring_size_max", minimum=3, maximum=20)
        if ring_size_min > ring_size_max:
            raise InvalidStructureError(
                "ring_size_min cannot exceed ring_size_max"
            )
        parent = self.store.get(candidate_id)
        generated = self.crem.cycle(
            parent.canonical_smiles,
            limit=limit,
            seed=seed,
            ring_size=(ring_size_min, ring_size_max),
        )
        return self._add_generated(
            generated=generated,
            operation="make_cycle",
            backend=self.crem.name,
            backend_version=self.crem.version,
            parent_candidate_ids=[candidate_id],
            parameters={
                "limit": limit,
                "seed": seed,
                "ring_size": [ring_size_min, ring_size_max],
            },
        )

    def replace_substructure(
        self,
        candidate_id: str,
        *,
        old_smarts: str,
        new_fragment_smiles: str,
        replace_all: bool = False,
        limit: int = 10,
        old_attachment_atom_index: int | None = None,
        new_attachment_atom_index: int | None = None,
    ) -> list[CandidateRecord]:
        _bounded_int(limit, name="limit", minimum=1, maximum=100)
        parent = self.store.get(candidate_id)
        generated = replace_substructure(
            parent.canonical_smiles,
            old_smarts,
            new_fragment_smiles,
            replace_all=replace_all,
            max_results=limit,
            old_attachment_atom_index=old_attachment_atom_index,
            new_attachment_atom_index=new_attachment_atom_index,
        )
        return self._add_generated(
            generated=generated,
            operation="replace_substructure",
            backend="rdkit",
            backend_version=rdkit_version(),
            parent_candidate_ids=[candidate_id],
            parameters={
                "old_smarts": old_smarts,
                "new_fragment_smiles": new_fragment_smiles,
                "replace_all": replace_all,
                "old_attachment_atom_index": old_attachment_atom_index,
                "new_attachment_atom_index": new_attachment_atom_index,
            },
        )

    def mutate_atom(
        self,
        candidate_id: str,
        *,
        atom_index: int,
        new_element: str,
    ) -> CandidateRecord:
        parent = self.store.get(candidate_id)
        smiles, provenance = mutate_atom(
            parent.canonical_smiles,
            atom_index,
            new_element,
        )
        return self._add_generated(
            generated=[(smiles, provenance)],
            operation="mutate_atom",
            backend="rdkit",
            backend_version=rdkit_version(),
            parent_candidate_ids=[candidate_id],
            parameters={"atom_index": atom_index, "new_element": new_element},
        )[0]

    def invert_atom_stereocenter(
        self,
        candidate_id: str,
        *,
        atom_index: int,
    ) -> CandidateRecord:
        parent = self.store.get(candidate_id)
        smiles, provenance = invert_atom_stereocenter(
            parent.canonical_smiles,
            atom_index,
        )
        return self._add_generated(
            generated=[(smiles, provenance)],
            operation="invert_atom_stereocenter",
            backend="rdkit",
            backend_version=rdkit_version(),
            parent_candidate_ids=[candidate_id],
            parameters={"atom_index": atom_index},
        )[0]

    def set_atom_stereocenter(
        self,
        candidate_id: str,
        *,
        atom_index: int,
        configuration: str,
    ) -> CandidateRecord:
        parent = self.store.get(candidate_id)
        smiles, provenance = set_atom_stereocenter(
            parent.canonical_smiles,
            atom_index,
            configuration,
        )
        return self._add_generated(
            generated=[(smiles, provenance)],
            operation="set_atom_stereocenter",
            backend="rdkit",
            backend_version=rdkit_version(),
            parent_candidate_ids=[candidate_id],
            parameters={
                "atom_index": atom_index,
                "configuration": configuration.strip().upper(),
            },
        )[0]

    def clear_atom_stereocenter(
        self,
        candidate_id: str,
        *,
        atom_index: int,
    ) -> CandidateRecord:
        parent = self.store.get(candidate_id)
        smiles, provenance = clear_atom_stereocenter(
            parent.canonical_smiles,
            atom_index,
        )
        return self._add_generated(
            generated=[(smiles, provenance)],
            operation="clear_atom_stereocenter",
            backend="rdkit",
            backend_version=rdkit_version(),
            parent_candidate_ids=[candidate_id],
            parameters={"atom_index": atom_index},
        )[0]

    def change_bond(
        self,
        candidate_id: str,
        *,
        begin_atom_index: int,
        end_atom_index: int,
        order: str,
    ) -> CandidateRecord:
        parent = self.store.get(candidate_id)
        smiles, provenance = change_bond(
            parent.canonical_smiles,
            begin_atom_index,
            end_atom_index,
            order,
        )
        return self._add_generated(
            generated=[(smiles, provenance)],
            operation="change_bond",
            backend="rdkit",
            backend_version=rdkit_version(),
            parent_candidate_ids=[candidate_id],
            parameters={
                "begin_atom_index": begin_atom_index,
                "end_atom_index": end_atom_index,
                "order": order,
            },
        )[0]

    def decompose_structure(self, candidate_id: str) -> list[str]:
        if self.profile == "chance":
            self.molcano.require()
        record = self.store.get(candidate_id)
        return self.molcano.decompose(record.canonical_smiles)

    def list_fragment_templates(
        self,
        *,
        query: str = "",
        kind: str | None = None,
        limit: int = 100,
    ) -> list[FragmentTemplate]:
        return self.templates.list(
            query=query,
            kind=kind,
            limit=max(1, min(limit, len(self.templates))),
        )

    def register_template(
        self,
        template_id: str,
        *,
        label: str | None = None,
    ) -> CandidateRecord:
        template = self.templates.get(template_id)
        return self.register_reference(
            template.smiles,
            label=label or f"template:{template.template_id}",
        )

    def fuse_candidate_with_template(
        self,
        candidate_id: str,
        *,
        candidate_edge_id: str,
        template_id: str,
        template_edge_id: str,
        max_attempts: int = 12,
    ) -> CandidateRecord:
        _bounded_int(max_attempts, name="max_attempts", minimum=2, maximum=200)
        if self.profile == "chance":
            self.molcano.require()
        parent = self.store.get(candidate_id)
        template = self.templates.get(template_id)
        candidate_edges = {
            edge.edge_id: edge
            for edge, _ in self.templates.unique_fusion_edges(parent.canonical_smiles)
        }
        template_edges = {edge.edge_id: edge for edge in template.fusion_edges}
        if candidate_edge_id not in candidate_edges:
            raise InvalidStructureError(
                f"unknown or non-fusible candidate edge: {candidate_edge_id}"
            )
        if template_edge_id not in template_edges:
            raise InvalidStructureError(
                f"unknown or non-fusible template edge: {template_edge_id}"
            )
        smiles, provenance = self.templates.fuse_pair(
            self.molcano,
            parent.canonical_smiles,
            candidate_edges[candidate_edge_id],
            template,
            template_edges[template_edge_id],
            max_attempts=max_attempts,
        )
        provenance["diffs_from_parents"] = [
            molecule_diff(parent.canonical_smiles, smiles)
        ]
        return self._add_generated(
            generated=[(smiles, provenance)],
            operation="fuse_candidate_with_template",
            backend=self.molcano.name,
            backend_version=self.molcano.version,
            parent_candidate_ids=[candidate_id],
            parameters={
                "candidate_edge_id": candidate_edge_id,
                "template_id": template_id,
                "template_edge_id": template_edge_id,
                "max_attempts": max_attempts,
            },
        )[0]

    def search_fused_cores(
        self,
        *,
        seed_template_id: str | None = None,
        seed_candidate_id: str | None = None,
        template_ids: list[str] | None = None,
        min_rings: int = 2,
        max_rings: int = 3,
        max_results: int = 10,
        beam_width: int = 24,
        max_heavy_atoms: int = 80,
        aromatic_only: bool = False,
    ) -> list[CandidateRecord]:
        if self.profile == "chance":
            self.molcano.require()
        if (seed_template_id is None) == (seed_candidate_id is None):
            raise InvalidStructureError(
                "provide exactly one of seed_template_id or seed_candidate_id"
            )
        if min_rings < 1 or max_rings < min_rings or max_rings > 12:
            raise InvalidStructureError("ring bounds must satisfy 1 <= min <= max <= 12")
        if not 1 <= max_results <= 100:
            raise InvalidStructureError("max_results must be between 1 and 100")
        if not 1 <= beam_width <= 200:
            raise InvalidStructureError("beam_width must be between 1 and 200")
        if not 10 <= max_heavy_atoms <= 300:
            raise InvalidStructureError("max_heavy_atoms must be between 10 and 300")

        parent_ids: list[str] = []
        if seed_candidate_id is not None:
            seed = self.store.get(seed_candidate_id)
            seed_smiles = seed.canonical_smiles
            parent_ids = [seed_candidate_id]
        else:
            seed_smiles = self.templates.get(str(seed_template_id)).smiles

        generated = self.templates.search_fused_cores(
            self.molcano,
            seed_smiles=seed_smiles,
            template_ids=template_ids,
            min_rings=min_rings,
            max_rings=max_rings,
            max_results=max_results,
            beam_width=beam_width,
            max_heavy_atoms=max_heavy_atoms,
            aromatic_only=aromatic_only,
        )
        return self._add_generated(
            generated=generated,
            operation="search_fused_cores",
            backend=self.molcano.name,
            backend_version=self.molcano.version,
            parent_candidate_ids=parent_ids,
            parameters={
                "seed_template_id": seed_template_id,
                "seed_candidate_id": seed_candidate_id,
                "template_ids": template_ids,
                "min_rings": min_rings,
                "max_rings": max_rings,
                "max_results": max_results,
                "beam_width": beam_width,
                "max_heavy_atoms": max_heavy_atoms,
                "aromatic_only": aromatic_only,
                "template_library_version": self.templates.version,
            },
        )

    def fuse_fragments(
        self,
        fragments: list[str],
        *,
        parent_candidate_ids: list[str] | None = None,
        max_attempts: int = 50,
    ) -> CandidateRecord:
        _bounded_int(max_attempts, name="max_attempts", minimum=2, maximum=200)
        if self.profile == "chance":
            self.molcano.require()
        for candidate_id in parent_candidate_ids or []:
            self.store.get(candidate_id)
        smiles, provenance = self.molcano.fuse(fragments, max_attempts=max_attempts)
        parent_smiles = [
            self.store.get(candidate_id).canonical_smiles
            for candidate_id in (parent_candidate_ids or [])
        ]
        if parent_smiles:
            provenance["diffs_from_parents"] = [
                molecule_diff(parent, smiles) for parent in parent_smiles
            ]
        return self._add_generated(
            generated=[(smiles, provenance)],
            operation="fuse_fragments",
            backend=self.molcano.name,
            backend_version=self.molcano.version,
            parent_candidate_ids=list(parent_candidate_ids or []),
            parameters={
                "fragments": fragments,
                "max_attempts": max_attempts,
            },
        )[0]

    def commit_batch(self, candidate_ids: list[str]) -> BatchRecord:
        return self.store.commit_batch(candidate_ids)

    def list_batches(self, *, limit: int = 20) -> list[BatchRecord]:
        return self.store.list_batches(limit=limit)
