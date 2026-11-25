"""MOLCANO fragment decomposition and assembly adapter."""

from __future__ import annotations

import importlib
from collections import Counter
from importlib.metadata import PackageNotFoundError, version
from typing import Any

from rdkit import Chem

from ..chemistry import parse_molecule, validate_smiles
from ..errors import BackendUnavailableError, InvalidStructureError, OperationFailedError
from ..models import BackendStatus


class MolcanoBackend:
    """Thin, validated wrapper around MOLCANO's converter functions."""

    name = "molcano"

    def __init__(self, *, required: bool = False):
        self.required = required
        self._converter_module: Any | None = None

    @property
    def version(self) -> str | None:
        try:
            return version("molcano")
        except PackageNotFoundError:
            return None

    def _converter(self) -> Any:
        if self._converter_module is not None:
            return self._converter_module
        try:
            self._converter_module = importlib.import_module("molcano.converter")
        except Exception as exc:
            raise BackendUnavailableError(
                "MOLCANO is required for fused-ring operations but could not be imported. "
                "Run scripts/install.ps1 or install the MOLCANO backend."
            ) from exc
        return self._converter_module

    def status(self) -> BackendStatus:
        try:
            self._converter()
        except BackendUnavailableError as exc:
            return BackendStatus(
                name=self.name,
                available=False,
                version=self.version,
                detail=str(exc),
                required=self.required,
            )
        return BackendStatus(
            name=self.name,
            available=True,
            version=self.version,
            detail="fragment decomposition and overlap-based assembly available",
            required=self.required,
        )

    def require(self) -> None:
        status = self.status()
        if not status.available:
            raise BackendUnavailableError(status.detail or "MOLCANO is unavailable")

    def decompose(self, smiles: str, *, max_ring_size: int = 12) -> list[str]:
        molecule = parse_molecule(smiles)
        canonical_smiles = Chem.MolToSmiles(molecule, canonical=True)
        converter = self._converter()
        fragments = converter.decompose(
            canonical_smiles,
            max_ring_size=max_ring_size,
            max_sequence_length=30,
        )
        if isinstance(fragments, tuple):
            fragments = fragments[0]
        output = [str(fragment) for fragment in fragments if str(fragment).strip()]
        if not output:
            raise OperationFailedError("MOLCANO could not decompose the supplied structure")
        return output

    def fuse(self, fragments: list[str], *, max_attempts: int = 50) -> tuple[str, dict[str, Any]]:
        if len(fragments) < 2:
            raise InvalidStructureError("fused-ring assembly requires at least two fragments")
        fragment_maps: list[set[int]] = []
        parsed_fragments: list[Chem.Mol] = []
        map_occurrences: Counter[int] = Counter()
        for index, fragment in enumerate(fragments):
            if not isinstance(fragment, str) or not fragment.strip():
                raise InvalidStructureError(f"fragment {index} must be a non-empty string")
            molecule = Chem.MolFromSmarts(fragment)
            if molecule is None:
                raise InvalidStructureError(f"fragment {index} is not valid MOLCANO notation")
            if len(Chem.GetMolFrags(molecule)) != 1:
                raise InvalidStructureError(f"fragment {index} must be one connected component")
            maps = [
                atom.GetAtomMapNum()
                for atom in molecule.GetAtoms()
                if atom.GetAtomMapNum() > 0
            ]
            if not maps:
                raise InvalidStructureError(
                    f"fragment {index} has no positive atom-map junction tags"
                )
            if len(maps) != len(set(maps)):
                raise InvalidStructureError(
                    f"fragment {index} repeats an atom-map junction tag"
                )
            fragment_maps.append(set(maps))
            parsed_fragments.append(molecule)
            map_occurrences.update(maps)

        # Every fragment must be reachable through at least one shared junction.
        # This catches unassemblable tag sets before MOLCANO silently drops input.
        parents = list(range(len(fragments)))

        def find(index: int) -> int:
            while parents[index] != index:
                parents[index] = parents[parents[index]]
                index = parents[index]
            return index

        for left in range(len(fragments)):
            for right in range(left + 1, len(fragments)):
                if fragment_maps[left].intersection(fragment_maps[right]):
                    parents[find(left)] = find(right)
        if len({find(index) for index in range(len(fragments))}) != 1:
            raise InvalidStructureError(
                "fragments do not share a connected set of junction tags"
            )
        expected_atoms = sum(
            molecule.GetNumAtoms() for molecule in parsed_fragments
        ) - sum(count - 1 for count in map_occurrences.values() if count > 1)

        converter = self._converter()
        assembled = converter.decode(fragments, max_attempt=max(2, max_attempts))
        if not isinstance(assembled, str) or not assembled.strip():
            raise OperationFailedError(
                "MOLCANO could not combine the fragments into one connected structure"
            )
        molecule = parse_molecule(assembled)
        if molecule.GetNumAtoms() != expected_atoms:
            raise OperationFailedError(
                "MOLCANO did not merge every input fragment: "
                f"expected {expected_atoms} heavy atoms, got {molecule.GetNumAtoms()}"
            )
        for atom in molecule.GetAtoms():
            atom.SetAtomMapNum(0)
        try:
            Chem.SanitizeMol(molecule)
        except Exception as exc:
            raise OperationFailedError(
                f"MOLCANO output failed sanitization after removing junction tags: {exc}"
            ) from exc
        canonical = validate_smiles(Chem.MolToSmiles(molecule, canonical=True))
        if not canonical.valid:
            raise OperationFailedError(
                "MOLCANO produced an invalid structure: " + "; ".join(canonical.messages)
            )
        return canonical.canonical_smiles or assembled, {
            "fragments": fragments,
            "max_attempts": max_attempts,
            "assembly": "shared_atom_map_overlap",
            "molcano_version": self.version,
        }
