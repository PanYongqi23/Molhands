"""Deterministic RDKit operations shared by all MolHands interfaces."""

from __future__ import annotations

import hashlib
from collections import Counter
from typing import Any

from rdkit import Chem, rdBase
from rdkit.Chem import Descriptors, Lipinski, rdMolDescriptors
from rdkit.Chem.rdMolDescriptors import CalcMolFormula

from .errors import InvalidStructureError
from .models import ValidationReport

_ALLOWED_ELEMENTS = {
    "H",
    "B",
    "C",
    "N",
    "O",
    "F",
    "Si",
    "P",
    "S",
    "Se",
    "Cl",
    "Br",
    "I",
}

_BOND_TYPES = {
    "single": Chem.BondType.SINGLE,
    "double": Chem.BondType.DOUBLE,
    "triple": Chem.BondType.TRIPLE,
    "aromatic": Chem.BondType.AROMATIC,
}


def rdkit_version() -> str:
    return rdBase.rdkitVersion


def parse_molecule(smiles: str) -> Chem.Mol:
    if not isinstance(smiles, str) or not smiles.strip():
        raise InvalidStructureError("SMILES must be a non-empty string")
    molecule = Chem.MolFromSmiles(smiles.strip())
    if molecule is None:
        raise InvalidStructureError("RDKit could not parse the supplied SMILES")
    try:
        Chem.SanitizeMol(molecule)
    except Exception as exc:
        raise InvalidStructureError(f"RDKit sanitization failed: {exc}") from exc
    return molecule


def canonicalize(molecule: Chem.Mol) -> str:
    return Chem.MolToSmiles(molecule, canonical=True, isomericSmiles=True)


def smiles_sha256(canonical_smiles: str) -> str:
    return hashlib.sha256(canonical_smiles.encode("utf-8")).hexdigest().upper()


def _get_inchi_key(molecule: Chem.Mol) -> str | None:
    try:
        key = Chem.MolToInchiKey(molecule)
    except (RuntimeError, ValueError):
        return None
    return key or None


def _fragment_count(molecule: Chem.Mol) -> int:
    return len(Chem.GetMolFrags(molecule))


def _aromatic_ring_count(molecule: Chem.Mol) -> int:
    count = 0
    for ring in Chem.GetSSSR(molecule):
        bonds = [
            molecule.GetBondBetweenAtoms(int(ring[i]), int(ring[(i + 1) % len(ring)]))
            for i in range(len(ring))
        ]
        if bonds and all(bond is not None and bond.GetIsAromatic() for bond in bonds):
            count += 1
    return count


def validate_smiles(smiles: str) -> ValidationReport:
    try:
        molecule = parse_molecule(smiles)
    except InvalidStructureError as exc:
        return ValidationReport(valid=False, messages=[str(exc)])
    canonical = canonicalize(molecule)
    messages: list[str] = []
    fragment_count = _fragment_count(molecule)
    if fragment_count != 1:
        messages.append(f"structure contains {fragment_count} disconnected components")
    if any(atom.GetSymbol() not in _ALLOWED_ELEMENTS for atom in molecule.GetAtoms()):
        messages.append("structure contains an unsupported element")
    if any(atom.GetNumRadicalElectrons() > 0 for atom in molecule.GetAtoms()):
        messages.append("structure contains an unpaired electron")
    return ValidationReport(
        valid=not messages,
        canonical_smiles=canonical,
        smiles_sha256=smiles_sha256(canonical),
        inchi_key=_get_inchi_key(molecule),
        molecular_formula=CalcMolFormula(molecule),
        heavy_atoms=molecule.GetNumHeavyAtoms(),
        total_atoms=molecule.GetNumAtoms(),
        ring_count=molecule.GetRingInfo().NumRings(),
        aromatic_ring_count=_aromatic_ring_count(molecule),
        formal_charge=Chem.GetFormalCharge(molecule),
        single_component=fragment_count == 1,
        messages=messages,
    )


def descriptor_summary(smiles: str) -> dict[str, Any]:
    molecule = parse_molecule(smiles)
    report = validate_smiles(smiles)
    return {
        **report.model_dump(),
        "molecular_weight": round(Descriptors.MolWt(molecule), 3),
        "clogp": round(Descriptors.MolLogP(molecule), 3),
        "tpsa": round(Descriptors.TPSA(molecule), 3),
        "h_bond_donors": Lipinski.NumHDonors(molecule),
        "h_bond_acceptors": Lipinski.NumHAcceptors(molecule),
        "rotatable_bonds": Lipinski.NumRotatableBonds(molecule),
        "fraction_csp3": round(rdMolDescriptors.CalcFractionCSP3(molecule), 4),
    }


def structural_inventory(smiles: str) -> dict[str, list[dict[str, Any]]]:
    """Return stable atom and bond indices for Agent-directed local edits."""
    molecule = parse_molecule(smiles)
    ring_atoms = {
        atom_index
        for ring in molecule.GetRingInfo().AtomRings()
        for atom_index in ring
    }
    atoms = []
    for atom in molecule.GetAtoms():
        atoms.append(
            {
                "atom_index": atom.GetIdx(),
                "element": atom.GetSymbol(),
                "aromatic": atom.GetIsAromatic(),
                "formal_charge": atom.GetFormalCharge(),
                "degree": atom.GetDegree(),
                "total_hydrogens": atom.GetTotalNumHs(),
                "in_ring": atom.GetIdx() in ring_atoms,
                "neighbor_indices": [neighbor.GetIdx() for neighbor in atom.GetNeighbors()],
                "chiral_tag": str(atom.GetChiralTag()),
            }
        )
    bonds = []
    for bond in molecule.GetBonds():
        bonds.append(
            {
                "bond_index": bond.GetIdx(),
                "begin_atom_index": bond.GetBeginAtomIdx(),
                "end_atom_index": bond.GetEndAtomIdx(),
                "order": str(bond.GetBondType()),
                "aromatic": bond.GetIsAromatic(),
                "in_ring": bond.IsInRing(),
            }
        )
    return {"atoms": atoms, "bonds": bonds}


def tanimoto_similarity(left: Chem.Mol, right: Chem.Mol) -> float:
    from rdkit.Chem import rdFingerprintGenerator

    generator = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
    left_fp = generator.GetFingerprint(left)
    right_fp = generator.GetFingerprint(right)
    from rdkit import DataStructs

    return float(DataStructs.TanimotoSimilarity(left_fp, right_fp))


def molecule_diff(parent_smiles: str, child_smiles: str) -> dict[str, Any]:
    parent = parse_molecule(parent_smiles)
    child = parse_molecule(child_smiles)

    parent_atoms = Counter(atom.GetSymbol() for atom in parent.GetAtoms())
    child_atoms = Counter(atom.GetSymbol() for atom in child.GetAtoms())
    removed_atoms = {
        element: parent_atoms[element] - child_atoms[element]
        for element in sorted(parent_atoms)
        if parent_atoms[element] > child_atoms[element]
    }
    added_atoms = {
        element: child_atoms[element] - parent_atoms[element]
        for element in sorted(child_atoms)
        if child_atoms[element] > parent_atoms[element]
    }

    def bond_counter(molecule: Chem.Mol) -> Counter[str]:
        return Counter(str(bond.GetBondType()) for bond in molecule.GetBonds())

    parent_bonds = bond_counter(parent)
    child_bonds = bond_counter(child)
    return {
        "parent_sha256": smiles_sha256(canonicalize(parent)),
        "child_sha256": smiles_sha256(canonicalize(child)),
        "changed": canonicalize(parent) != canonicalize(child),
        "parent_formula": CalcMolFormula(parent),
        "child_formula": CalcMolFormula(child),
        "added_atoms": added_atoms,
        "removed_atoms": removed_atoms,
        "parent_bonds": dict(parent_bonds),
        "child_bonds": dict(child_bonds),
        "parent_heavy_atoms": parent.GetNumHeavyAtoms(),
        "child_heavy_atoms": child.GetNumHeavyAtoms(),
        "parent_ring_count": parent.GetRingInfo().NumRings(),
        "child_ring_count": child.GetRingInfo().NumRings(),
        "parent_aromatic_ring_count": _aromatic_ring_count(parent),
        "child_aromatic_ring_count": _aromatic_ring_count(child),
        "tanimoto": round(tanimoto_similarity(parent, child), 6),
    }


def mutate_atom(smiles: str, atom_index: int, new_element: str) -> tuple[str, dict[str, Any]]:
    if new_element not in _ALLOWED_ELEMENTS - {"H"}:
        raise InvalidStructureError(f"unsupported replacement element: {new_element}")
    molecule = parse_molecule(smiles)
    if atom_index < 0 or atom_index >= molecule.GetNumAtoms():
        raise InvalidStructureError(f"atom index {atom_index} is outside 0..{molecule.GetNumAtoms() - 1}")
    old_element = molecule.GetAtomWithIdx(atom_index).GetSymbol()
    if old_element == new_element:
        raise InvalidStructureError("requested atom mutation does not change the element")
    editable = Chem.RWMol(molecule)
    atom = editable.GetAtomWithIdx(atom_index)
    atom.SetAtomicNum(Chem.GetPeriodicTable().GetAtomicNumber(new_element))
    atom.SetNoImplicit(False)
    product = editable.GetMol()
    try:
        Chem.SanitizeMol(product)
    except Exception as exc:
        raise InvalidStructureError(f"atom mutation produces an invalid structure: {exc}") from exc
    output = canonicalize(product)
    return output, {
        "parent": canonicalize(molecule),
        "atom_index": atom_index,
        "old_element": old_element,
        "new_element": new_element,
        "actual_diff": molecule_diff(canonicalize(molecule), output),
    }


def change_bond(
    smiles: str,
    begin_atom_index: int,
    end_atom_index: int,
    order: str,
) -> tuple[str, dict[str, Any]]:
    if order not in _BOND_TYPES:
        raise InvalidStructureError(f"unsupported bond order: {order}")
    molecule = parse_molecule(smiles)
    atom_count = molecule.GetNumAtoms()
    for atom_index in (begin_atom_index, end_atom_index):
        if atom_index < 0 or atom_index >= atom_count:
            raise InvalidStructureError(f"atom index {atom_index} is outside 0..{atom_count - 1}")
    bond = molecule.GetBondBetweenAtoms(begin_atom_index, end_atom_index)
    if bond is None:
        raise InvalidStructureError("the specified atom pair is not bonded")
    old_order = str(bond.GetBondType())
    editable = Chem.RWMol(molecule)
    editable.GetBondBetweenAtoms(begin_atom_index, end_atom_index).SetBondType(_BOND_TYPES[order])
    product = editable.GetMol()
    try:
        Chem.SanitizeMol(product)
    except Exception as exc:
        raise InvalidStructureError(f"bond change produces an invalid structure: {exc}") from exc
    output = canonicalize(product)
    return output, {
        "parent": canonicalize(molecule),
        "begin_atom_index": begin_atom_index,
        "end_atom_index": end_atom_index,
        "old_order": old_order,
        "new_order": order,
        "actual_diff": molecule_diff(canonicalize(molecule), output),
    }


def replace_substructure(
    smiles: str,
    old_smarts: str,
    new_fragment_smiles: str,
    replace_all: bool = False,
    max_results: int = 20,
) -> list[tuple[str, dict[str, Any]]]:
    parent = parse_molecule(smiles)
    query = Chem.MolFromSmarts(old_smarts)
    if query is None:
        raise InvalidStructureError("old_smarts is not a valid SMARTS expression")
    replacement = parse_molecule(new_fragment_smiles)
    matches = parent.GetSubstructMatches(query)
    if not matches:
        raise InvalidStructureError("old_smarts does not match the parent structure")
    products = Chem.ReplaceSubstructs(
        parent,
        query,
        replacement,
        replaceAll=replace_all,
    )
    rows: list[tuple[str, dict[str, Any]]] = []
    seen: set[str] = set()
    for product in products:
        try:
            Chem.SanitizeMol(product)
            output = canonicalize(product)
        except (RuntimeError, ValueError):
            continue
        if output == canonicalize(parent) or output in seen:
            continue
        seen.add(output)
        rows.append(
            (
                output,
                {
                    "parent": canonicalize(parent),
                    "old_smarts": old_smarts,
                    "new_fragment_smiles": canonicalize(replacement),
                    "replace_all": replace_all,
                    "match_count": len(matches),
                    "actual_diff": molecule_diff(canonicalize(parent), output),
                },
            )
        )
        if len(rows) >= max_results:
            break
    return rows
