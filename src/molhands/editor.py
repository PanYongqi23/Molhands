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
    descriptor_summary,
    molecule_diff,
    mutate_atom,
    rdkit_version,
    replace_substructure,
    structural_inventory,
    validate_smiles,
)
from .errors import (
    BackendUnavailableError,
    DuplicateCandidateError,
    InvalidStructureError,
    OperationFailedError,
)
from .models import BackendStatus, BatchRecord, CandidateRecord, HealthReport
from .store import CandidateStore, record_candidate


def _package_version(name: str) -> str | None:
    try:
        return version(name)
    except PackageNotFoundError:
        return None


class MolHands:
    """Stateful editor used by one agent workflow or research session."""

    def __init__(
        self,
        *,
        profile: str | None = None,
        state_dir: str | Path | None = None,
        crem_db: str | Path | None = None,
        fragment_source: str | Path | None = None,
        enforce_profile: bool = True,
    ):
        self.profile = (profile or os.environ.get("MOLHANDS_PROFILE") or "general").lower()
        if self.profile not in {"general", "chance"}:
            raise ValueError("MOLHANDS_PROFILE must be 'general' or 'chance'")

        root = Path(
            state_dir
            or os.environ.get("MOLHANDS_STATE_DIR")
            or (Path.cwd() / ".molhands")
        ).resolve()
        root.mkdir(parents=True, exist_ok=True)
        self.state_dir = root
        self.crem_db = Path(
            crem_db
            or os.environ.get("MOLHANDS_CREM_DB")
            or (root / "crem_fragments.db")
        ).resolve()

        source = fragment_source or os.environ.get("MOLHANDS_FRAGMENT_SOURCE")
        if source:
            self.fragment_source = Path(source).resolve()
        else:
            self.fragment_source = Path(
                str(files("molhands").joinpath("data/seed_fragments.smi"))
            )

        self.store = CandidateStore(root / "candidates.db")
        self.molcano = MolcanoBackend(required=self.profile == "chance")
        self.crem = CremBackend(
            self.crem_db,
            fragment_source=self.fragment_source,
        )

        if enforce_profile:
            self._enforce_profile()

    def _enforce_profile(self) -> None:
        if self.profile == "chance" and not self.molcano.status().available:
            raise BackendUnavailableError(
                "The CHANCE profile requires MOLCANO. Install it with scripts/install.ps1."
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
            version=_package_version("molhands") or "0.1.0.dev0",
            profile=self.profile,
            ready=all(item.available for item in backends if item.required or item.name == "rdkit"),
            state_db=str(self.store.path),
            crem_db=str(self.crem_db),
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
        for smiles, provenance in generated:
            validation = validate_smiles(smiles)
            if not validation.valid:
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
                continue
        if not records:
            raise OperationFailedError(
                "backend output contained no new, valid, non-duplicate candidate"
            )
        return records

    def mutate_fragment(
        self,
        candidate_id: str,
        *,
        limit: int = 5,
        seed: int | None = None,
        max_size: int = 10,
    ) -> list[CandidateRecord]:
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
    ) -> list[CandidateRecord]:
        parent = self.store.get(candidate_id)
        generated = replace_substructure(
            parent.canonical_smiles,
            old_smarts,
            new_fragment_smiles,
            replace_all=replace_all,
            max_results=limit,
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

    def fuse_fragments(
        self,
        fragments: list[str],
        *,
        parent_candidate_ids: list[str] | None = None,
        max_attempts: int = 50,
    ) -> CandidateRecord:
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
