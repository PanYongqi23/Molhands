"""CReM fragment mutation, growth, linking, and ring-closure adapter."""

from __future__ import annotations

import gc
from collections.abc import Iterable
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any

from rdkit import Chem

from ..chemistry import canonicalize, parse_molecule
from ..errors import BackendUnavailableError, OperationFailedError
from ..models import BackendStatus
from ..utils import ensure_parent


def _take_unique(items: Iterable[str], *, limit: int, excluded: set[str]) -> list[str]:
    output: list[str] = []
    seen = set(excluded)
    iterator = iter(items)
    try:
        for item in iterator:
            if not item or item in seen:
                continue
            seen.add(item)
            output.append(item)
            if len(output) >= limit:
                break
    finally:
        close = getattr(iterator, "close", None)
        if close is not None:
            close()
        # CReM closes SQLite context managers by relying on connection
        # finalization. On Windows that can keep a freshly built temporary
        # fragment database locked until cyclic garbage collection runs.
        gc.collect()
    return output


def _canonical_generated(items: Iterable[str]) -> Iterable[str]:
    iterator = iter(items)
    try:
        for item in iterator:
            molecule = Chem.MolFromSmiles(item)
            if molecule is not None:
                yield canonicalize(molecule)
    finally:
        close = getattr(iterator, "close", None)
        if close is not None:
            close()


class CremBackend:
    """CReM operations backed by a local fragment database."""

    name = "crem"

    def __init__(
        self,
        db_path: str | Path,
        *,
        fragment_source: str | Path | None = None,
        required: bool = False,
    ):
        self.db_path = Path(db_path)
        self.fragment_source = Path(fragment_source) if fragment_source else None
        self.required = required
        self._db_info: dict[str, Any] | None = None

    @staticmethod
    def _load_modules():
        """Import CReM only when a fragment operation needs it."""
        try:
            from crem.crem import grow_mol, link_mols, make_cycle, mutate_mol
            from crem.db import create_db, get_db_info
        except ImportError as exc:
            raise BackendUnavailableError(
                "The CReM backend is optional and is not installed. "
                'Install it with `pip install "molhands[crem]"`.'
            ) from exc
        return {
            "grow_mol": grow_mol,
            "link_mols": link_mols,
            "make_cycle": make_cycle,
            "mutate_mol": mutate_mol,
            "create_db": create_db,
            "get_db_info": get_db_info,
        }

    @property
    def version(self) -> str | None:
        try:
            return version("crem")
        except PackageNotFoundError:
            return None

    def status(self) -> BackendStatus:
        try:
            self._load_modules()
        except BackendUnavailableError as exc:
            return BackendStatus(
                name=self.name,
                available=False,
                version=self.version,
                detail=str(exc),
                required=self.required,
            )
        if not self.db_path.exists():
            return BackendStatus(
                name=self.name,
                available=not self.required,
                version=self.version,
                detail=(
                    f"configured fragment database does not exist: {self.db_path}"
                    if self.required
                    else "starter database will be built on first fragment operation"
                ),
                required=self.required,
            )
        try:
            info = self.database_info()
        except (OSError, ValueError, RuntimeError) as exc:
            return BackendStatus(
                name=self.name,
                available=False,
                version=self.version,
                detail=f"invalid CReM fragment database: {exc}",
                required=self.required,
            )
        return BackendStatus(
            name=self.name,
            available=True,
            version=self.version,
            detail=(
                f"fragment database v{info['version']}: {self.db_path}; "
                f"sets={info['has_sets']}"
            ),
            required=self.required,
        )

    def database_info(self) -> dict[str, Any]:
        if self._db_info is None:
            if not self.db_path.exists():
                raise BackendUnavailableError(
                    f"CReM fragment database does not exist: {self.db_path}"
                )
            get_db_info = self._load_modules()["get_db_info"]
            self._db_info = get_db_info(self.db_path)
        return self._db_info

    def _set_names(self) -> set[str] | None:
        info = self.database_info()
        if not info["has_sets"]:
            return None
        names = set(info["radius_tables"].get("radius3", []))
        if "molhands" in names:
            return {"molhands"}
        return names or None

    def ensure_database(self) -> None:
        if self.db_path.exists():
            return
        if self.required:
            raise BackendUnavailableError(
                f"configured CReM fragment database does not exist: {self.db_path}. "
                "Run `molhands data use-fragment-db <path>` or "
                "`molhands data install-standard-fragment-db`."
            )
        source = self.fragment_source
        if source is None:
            raise BackendUnavailableError(
                "CReM fragment database is missing and no fragment source was supplied"
            )
        if not source.exists():
            raise BackendUnavailableError(f"CReM fragment source does not exist: {source}")
        ensure_parent(self.db_path)
        create_db = self._load_modules()["create_db"]
        create_db(
            input=source,
            output=self.db_path,
            set_name="molhands",
            radii=(1, 2, 3, 4, 5),
            ncpu=1,
            max_heavy_atoms=40,
            mode=1,
            frag_mode="both_optimal",
            verbose=False,
        )
        self._db_info = None

    def mutate(
        self,
        smiles: str,
        *,
        limit: int = 5,
        seed: int | None = None,
        max_size: int = 10,
    ) -> list[tuple[str, dict[str, Any]]]:
        self.ensure_database()
        parent = parse_molecule(smiles)
        parent_scaffold = Chem.MolToSmiles(parent)
        mutate_mol = self._load_modules()["mutate_mol"]
        generated = mutate_mol(
            parent,
            db_name=str(self.db_path),
            radius=3,
            min_size=0,
            max_size=max_size,
            max_replacements=limit,
            return_mol=False,
            ncores=1,
            set_names=self._set_names(),
            seed=seed,
        )
        canonical = _take_unique(
            _canonical_generated(generated),
            limit=limit,
            excluded={parent_scaffold},
        )
        if not canonical:
            raise OperationFailedError(
                "CReM produced no distinct valid mutations from this structure and fragment database"
            )
        return [
            (
                smiles_value,
                {
                    "fragment_database": str(self.db_path),
                    "mode": "mutate",
                    "seed": seed,
                },
            )
            for smiles_value in canonical
        ]

    def grow(
        self,
        smiles: str,
        *,
        limit: int = 5,
        seed: int | None = None,
        max_atoms: int = 4,
    ) -> list[tuple[str, dict[str, Any]]]:
        self.ensure_database()
        parent = parse_molecule(smiles)
        parent_smiles = canonicalize(parent)
        grow_mol = self._load_modules()["grow_mol"]
        generated = grow_mol(
            parent,
            db_name=str(self.db_path),
            radius=3,
            min_atoms=1,
            max_atoms=max_atoms,
            max_replacements=limit,
            return_mol=False,
            ncores=1,
            set_names=self._set_names(),
            seed=seed,
        )
        canonical = _take_unique(
            _canonical_generated(generated),
            limit=limit,
            excluded={parent_smiles},
        )
        if not canonical:
            raise OperationFailedError(
                "CReM produced no distinct valid fragment growth from this structure"
            )
        return [
            (
                smiles_value,
                {
                    "fragment_database": str(self.db_path),
                    "mode": "grow",
                    "seed": seed,
                },
            )
            for smiles_value in canonical
        ]

    def link(
        self,
        left_smiles: str,
        right_smiles: str,
        *,
        limit: int = 5,
        seed: int | None = None,
        max_atoms: int = 4,
    ) -> list[tuple[str, dict[str, Any]]]:
        self.ensure_database()
        left = parse_molecule(left_smiles)
        right = parse_molecule(right_smiles)
        link_mols = self._load_modules()["link_mols"]
        generated = link_mols(
            left,
            right,
            db_name=str(self.db_path),
            radius=3,
            min_atoms=1,
            max_atoms=max_atoms,
            max_replacements=limit,
            return_mol=False,
            ncores=1,
            set_names=self._set_names(),
            seed=seed,
        )
        excluded = {canonicalize(left), canonicalize(right)}
        canonical = _take_unique(
            _canonical_generated(generated),
            limit=limit,
            excluded=excluded,
        )
        if not canonical:
            raise OperationFailedError(
                "CReM produced no distinct valid linked structure from these molecules"
            )
        return [
            (
                smiles_value,
                {
                    "fragment_database": str(self.db_path),
                    "mode": "link",
                    "seed": seed,
                },
            )
            for smiles_value in canonical
        ]

    def cycle(
        self,
        smiles: str,
        *,
        limit: int = 5,
        seed: int | None = None,
        ring_size: tuple[int, int] = (5, 7),
    ) -> list[tuple[str, dict[str, Any]]]:
        self.ensure_database()
        if int(self.database_info()["version"]) < 1:
            raise BackendUnavailableError(
                "CReM ring closure requires a v1 fragment database. "
                "Use MOLCANO fused-ring operations with the installed v0 database."
            )
        parent = parse_molecule(smiles)
        parent_smiles = canonicalize(parent)
        make_cycle = self._load_modules()["make_cycle"]
        generated = make_cycle(
            parent,
            db_name=str(self.db_path),
            radius=3,
            ring_size=ring_size,
            ring_closures=True,
            min_atoms=1,
            max_atoms=4,
            max_replacements=limit,
            return_mol=False,
            ncores=1,
            set_names=self._set_names(),
            seed=seed,
        )
        canonical = _take_unique(
            _canonical_generated(generated),
            limit=limit,
            excluded={parent_smiles},
        )
        if not canonical:
            raise OperationFailedError(
                "CReM produced no distinct valid ring closure from this structure"
            )
        return [
            (
                smiles_value,
                {
                    "fragment_database": str(self.db_path),
                    "mode": "make_cycle",
                    "ring_size": list(ring_size),
                    "seed": seed,
                },
            )
            for smiles_value in canonical
        ]
