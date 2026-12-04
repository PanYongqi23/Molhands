"""Frozen, real-molecule stress split for MolHands model evaluation.

The source structures are curated PubChem records rather than synthetic toy
scaffolds. Task targets are constructed through the public MolHands operations
and then written as immutable benchmark data. Do not tune prompts or adapters
against this split after its lock file is generated.
"""

from __future__ import annotations

import hashlib
import json
import tempfile
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from molhands import MolHands
from molhands.chemistry import parse_molecule, validate_smiles
from molhands.errors import MolHandsError

from .models import Difficulty, OracleSpec, Task
from .tasks import load_tasks


@dataclass(frozen=True)
class RealMolecule:
    domain: str
    label: str
    cid: int
    smiles: str


CALIBRATION_MOLECULES = [
    RealMolecule(
        "nfa",
        "Y6 non-fullerene acceptor",
        145705715,
        "CCCCCCCCCCCC1=C(SC2=C1SC3=C2N(C4=C3C5=NSN=C5C6=C4N("
        "C7=C6SC8=C7SC(=C8CCCCCCCCCCC)C=C9C(=C(C#N)C#N)C1=CC(=C(C=C1C9=O)F)F)"
        "CC(CC)CCCC)CC(CC)CCCC)C=C1C(=C(C#N)C#N)C2=CC(=C(C=C2C1=O)F)F",
    ),
    RealMolecule(
        "nfa",
        "ITIC non-fullerene acceptor",
        136212909,
        "CCCCCCC1=CC=C(C=C1)C2(C3=CC4=C(C=C3C5=C2C6=C(S5)C=C(S6)C=C7"
        "C(=C(C#N)C#N)C8=CC=CC=C8C7=O)C(C9=C4SC1=C9SC(=C1)C=C1C(=C("
        "C#N)C#N)C2=CC=CC=C2C1=O)(C1=CC=C(C=C1)CCCCCC)"
        "C1=CC=C(C=C1)CCCCCC)C1=CC=C(C=C1)CCCCCC",
    ),
    RealMolecule(
        "tadf",
        "4CzIPN TADF emitter",
        102198498,
        "C1=CC=C2C(=C1)C3=CC=CC=C3N2C4=C(C(=C(C(=C4C#N)N5C6=CC=CC=C6"
        "C7=CC=CC=C75)N8C9=CC=CC=C9C1=CC=CC=C18)N1C2=CC=CC=C2"
        "C2=CC=CC=C21)C#N",
    ),
    RealMolecule(
        "tadf",
        "DMAC-DPS TADF emitter",
        59399558,
        "CC1(C2=CC=CC=C2N(C3=CC=CC=C31)C4=CC=C(C=C4)S(=O)(=O)"
        "C5=CC=C(C=C5)N6C7=CC=CC=C7C(C8=CC=CC=C86)(C)C)C",
    ),
    RealMolecule(
        "electrolyte",
        "fluoroethylene carbonate",
        2769656,
        "C1C(OC(=O)O1)F",
    ),
    RealMolecule(
        "electrolyte",
        "propylene carbonate",
        7924,
        "CC1COC(=O)O1",
    ),
    RealMolecule(
        "natural_product",
        "taxifolin",
        439533,
        "C1=CC(=C(C=C1[C@@H]2[C@H](C(=O)C3=C(C=C(C=C3O2)O)O)O)O)O",
    ),
    RealMolecule(
        "natural_product",
        "quinine",
        3034034,
        "COC1=CC2=C(C=CN=C2C=C1)[C@H]([C@@H]3C[C@@H]4CCN3"
        "[C@@H]4C=C)O",
    ),
    RealMolecule(
        "sugar",
        "D-glucose",
        5793,
        "C([C@@H]1[C@H]([C@@H]([C@H](C(O1)O)O)O)O)O",
    ),
    RealMolecule(
        "sugar",
        "sucrose",
        5988,
        "C([C@@H]1[C@H]([C@@H]([C@H]([C@H](O1)O[C@]2([C@H]"
        "([C@@H]([C@H](O2)CO)O)O)CO)O)O)O)O",
    ),
    RealMolecule(
        "lipid",
        "oleic acid",
        445639,
        "CCCCCCCC/C=C\\CCCCCCCC(=O)O",
    ),
    RealMolecule(
        "lipid",
        "1,2-dipalmitoyl-sn-glycero-3-phosphocholine",
        452110,
        "CCCCCCCCCCCCCCCC(=O)OC[C@H](COP(=O)([O-])OCC[N+](C)(C)C)"
        "OC(=O)CCCCCCCCCCCCCCC",
    ),
    RealMolecule(
        "peptide",
        "glutathione",
        124886,
        "C(CC(=O)N[C@@H](CS)C(=O)NCC(=O)O)[C@@H](C(=O)O)N",
    ),
    RealMolecule(
        "peptide",
        "carnosine",
        439224,
        "C1=C(NC=N1)C[C@@H](C(=O)O)NC(=O)CCN",
    ),
]


FINAL_MOLECULES = [
    RealMolecule(
        "nfa",
        "IEICO-4F non-fullerene acceptor",
        146627104,
        "CCCCCCC1=CC=C(C=C1)C2(C3=CC4=C(C=C3C5=C2C=C(S5)C6=C(C=C(S6)"
        "/C=C\\7/C(=C(C#N)C#N)C8=CC(=C(C=C8C7=O)F)F)OCC(CC)CCCC)"
        "C(C9=C4SC(=C9)C1=C(C=C(S1)/C=C\\1/C(=C(C#N)C#N)C2=CC(=C("
        "C=C2C1=O)F)F)OCC(CC)CCCC)(C1=CC=C(C=C1)CCCCCC)"
        "C1=CC=C(C=C1)CCCCCC)C1=CC=C(C=C1)CCCCCC",
    ),
    RealMolecule(
        "nfa",
        "IT-4F non-fullerene acceptor",
        135395313,
        "CCCCCCC1=CC=C(C=C1)C2(C3=CC4=C(C=C3C5=C2C6=C(S5)C=C(S6)"
        "/C=C\\7/C(=C(C#N)C#N)C8=CC(=C(C=C8C7=O)F)F)C(C9=C4SC1=C9"
        "SC(=C1)/C=C\\1/C(=C(C#N)C#N)C2=CC(=C(C=C2C1=O)F)F)"
        "(C1=CC=C(C=C1)CCCCCC)C1=CC=C(C=C1)CCCCCC)"
        "C1=CC=C(C=C1)CCCCCC",
    ),
    RealMolecule(
        "tadf",
        "4CzPN TADF emitter",
        101136487,
        "C1=CC=C2C(=C1)C3=CC=CC=C3N2C4=C(C(=C(C(=C4C#N)C#N)"
        "N5C6=CC=CC=C6C7=CC=CC=C75)N8C9=CC=CC=C9C1=CC=CC=C18)"
        "N1C2=CC=CC=C2C2=CC=CC=C21",
    ),
    RealMolecule(
        "tadf",
        "CzDBA TADF emitter",
        132452086,
        "B1(C2=CC=CC=C2B(C3=CC=CC=C31)C4=C(C=C(C=C4C)N5C6=CC=CC=C6"
        "C7=CC=CC=C75)C)C8=C(C=C(C=C8C)N9C1=CC=CC=C1C1=CC=CC=C19)C",
    ),
    RealMolecule(
        "electrolyte",
        "diethyl carbonate",
        7766,
        "CCOC(=O)OCC",
    ),
    RealMolecule(
        "electrolyte",
        "tetrahydrofuran",
        8028,
        "C1CCOC1",
    ),
    RealMolecule(
        "natural_product",
        "paclitaxel",
        36314,
        "CC1=C2[C@H](C(=O)[C@@]3([C@H](C[C@@H]4[C@]([C@H]3"
        "[C@@H]([C@@](C2(C)C)(C[C@@H]1OC(=O)[C@@H]([C@H](C5=CC=CC=C5)"
        "NC(=O)C6=CC=CC=C6)O)O)OC(=O)C7=CC=CC=C7)(CO4)OC(=O)C)O)C)"
        "OC(=O)C",
    ),
    RealMolecule(
        "natural_product",
        "berberine",
        2353,
        "COC1=C(C2=C[N+]3=C(C=C2C=C1)C4=CC5=C(C=C4CC3)OCO5)OC",
    ),
    RealMolecule(
        "sugar",
        "trehalose",
        7427,
        "C([C@@H]1[C@H]([C@@H]([C@H]([C@H](O1)O[C@@H]2[C@@H]"
        "([C@H]([C@@H]([C@H](O2)CO)O)O)O)O)O)O)O",
    ),
    RealMolecule(
        "sugar",
        "maltose",
        439186,
        "C([C@@H]1[C@H]([C@@H]([C@H]([C@H](O1)O[C@@H]2[C@H]"
        "(OC([C@@H]([C@H]2O)O)O)CO)O)O)O)O",
    ),
    RealMolecule(
        "lipid",
        "linoleic acid",
        5280450,
        "CCCCC/C=C\\C/C=C\\CCCCCCCC(=O)O",
    ),
    RealMolecule(
        "lipid",
        "DOPC phospholipid",
        10350317,
        "CCCCCCCC/C=C\\CCCCCCCC(=O)OC[C@H](COP(=O)([O-])OCC"
        "[N+](C)(C)C)OC(=O)CCCCCCC/C=C\\CCCCCCCC",
    ),
    RealMolecule(
        "peptide",
        "leupeptin",
        72429,
        "CC(C)C[C@@H](C(=O)N[C@@H](CC(C)C)C(=O)N[C@@H](CCCN=C(N)N)"
        "C=O)NC(=O)C",
    ),
    RealMolecule(
        "peptide",
        "bacitracin",
        10909430,
        "CC[C@H](C)[C@H]1C(=O)N[C@@H](C(=O)N[C@H](C(=O)N[C@@H]"
        "(C(=O)N[C@H](C(=O)NCCCC[C@@H](C(=O)N[C@@H](C(=O)N1)CCCN)"
        "NC(=O)[C@H]([C@@H](C)CC)NC(=O)[C@@H](CCC(=O)O)NC(=O)"
        "[C@H](CC(C)C)NC(=O)[C@@H]2CSC(=N2)[C@H]([C@@H](C)CC)N)"
        "CC(=O)N)CC(=O)O)CC3=CN=CN3)CC4=CC=CC=C4",
    ),
]


REAL_MOLECULES = FINAL_MOLECULES


REPLACEMENT_PREFERENCES = {
    "nfa": [("[F]", "Cl"), ("[C]#N", "F"), ("[OX2H1]", "N")],
    "tadf": [("[C]#N", "F"), ("[F]", "Cl")],
    "electrolyte": [
        ("[F]", "Cl"),
        ("[OX2H1]", "N"),
        ("[OX2]", "N"),
        ("[CH3]", "Cl"),
    ],
    "natural_product": [
        ("[OX2H1]", "N"),
        ("[OX2H1]", "F"),
        ("[CH3]", "Cl"),
    ],
    "sugar": [("[OX2H1]", "F"), ("[OX2H1]", "N")],
    "lipid": [("[OX2H1]", "N"), ("[F]", "Cl")],
    "peptide": [("[SH]", "O"), ("[OX2H1]", "N"), ("[CH3]", "Cl")],
}


def _canonical_source(source: RealMolecule) -> RealMolecule:
    report = validate_smiles(source.smiles)
    if not report.valid or report.canonical_smiles is None:
        raise ValueError(
            f"{source.label} is not a valid single structure: {report.messages}"
        )
    return RealMolecule(
        domain=source.domain,
        label=source.label,
        cid=source.cid,
        smiles=report.canonical_smiles,
    )


def _difficulty(source: RealMolecule) -> Difficulty:
    heavy_atoms = validate_smiles(source.smiles).heavy_atoms or 0
    if heavy_atoms >= 60:
        return "hard"
    if heavy_atoms >= 25:
        return "medium"
    return "medium"


def _base_tags(source: RealMolecule, operation: str) -> list[str]:
    return [
        "functional-molecule",
        "complex-molecule",
        f"domain:{source.domain}",
        f"molecule:{source.label.casefold().replace(' ', '-')}",
        f"pubchem-cid:{source.cid}",
        f"operation:{operation}",
    ]


def _instruction_prefix(source: RealMolecule) -> str:
    return f"{source.label}（PubChem CID {source.cid}，{source.smiles}）"


def _atom_task(
    source: RealMolecule,
    *,
    target_slugs: str,
) -> Task:
    molecule = parse_molecule(source.smiles)
    replacements = {
        "F": ["Cl"],
        "O": ["S", "N"],
        "N": ["O"],
        "S": ["Se", "O"],
        "C": ["N", "Si"],
    }
    atom_order = sorted(
        range(molecule.GetNumAtoms()),
        key=lambda index: (
            {"F": 0, "S": 1, "O": 2, "N": 3, "C": 4}.get(
                molecule.GetAtomWithIdx(index).GetSymbol(),
                9,
            ),
            index,
        ),
    )
    with tempfile.TemporaryDirectory(prefix="molhands-holdout-atom-") as workdir:
        editor = MolHands(profile="general", state_dir=workdir, enforce_profile=False)
        parent = editor.register_reference(source.smiles, label="holdout:parent")
        for atom_index in atom_order:
            atom = molecule.GetAtomWithIdx(atom_index)
            for element in replacements.get(atom.GetSymbol(), []):
                try:
                    candidate = editor.mutate_atom(
                        parent.candidate_id,
                        atom_index=atom_index,
                        new_element=element,
                    )
                except MolHandsError:
                    continue
                return Task(
                    task_id=f"holdout-{source.domain}-{target_slugs}-atom-{atom_index}",
                    family="atom_edit",
                    difficulty=_difficulty(source),
                    split="test",
                    instruction=(
                        f"将 {_instruction_prefix(source)} 中原子索引 {atom_index}"
                        f" 的元素从 {atom.GetSymbol()} 改为 {element}，保持其余结构不变。"
                    ),
                    parent_smiles=[source.smiles],
                    operation="mutate_atom",
                    operation_arguments={
                        "atom_index": atom_index,
                        "new_element": element,
                    },
                    oracle=OracleSpec(
                        kind="exact",
                        expected_smiles=[candidate.canonical_smiles],
                    ),
                    tags=[
                        *_base_tags(source, "mutate_atom"),
                        "local-edit",
                        "element-change",
                    ],
                    source="molhands-holdout-real-molecules-v1",
                )
    raise RuntimeError(f"{source.label}: no valid atom mutation was found")


def _bond_task(source: RealMolecule, *, target_slugs: str) -> Task:
    molecule = parse_molecule(source.smiles)
    priority = {
        ("DOUBLE", "single"): 0,
        ("TRIPLE", "single"): 1,
        ("TRIPLE", "double"): 2,
        ("SINGLE", "double"): 3,
        ("SINGLE", "triple"): 4,
    }
    attempts = []
    for bond in molecule.GetBonds():
        old = str(bond.GetBondType())
        for order in ("single", "double", "triple"):
            if old.casefold() != order.casefold():
                attempts.append(
                    (
                        priority.get((old, order), 9),
                        bond.GetBeginAtomIdx(),
                        bond.GetEndAtomIdx(),
                        old,
                        order,
                    )
                )
    attempts.sort()
    with tempfile.TemporaryDirectory(prefix="molhands-holdout-bond-") as workdir:
        editor = MolHands(profile="general", state_dir=workdir, enforce_profile=False)
        parent = editor.register_reference(source.smiles, label="holdout:parent")
        for _rank, begin, end, old, order in attempts:
            try:
                candidate = editor.change_bond(
                    parent.candidate_id,
                    begin_atom_index=begin,
                    end_atom_index=end,
                    order=order,
                )
            except MolHandsError:
                continue
            return Task(
                task_id=(
                    f"holdout-{source.domain}-{target_slugs}-bond-{begin}-{end}"
                ),
                family="bond_edit",
                difficulty=_difficulty(source),
                split="test",
                instruction=(
                    f"将 {_instruction_prefix(source)} 中原子 {begin} 和 {end}"
                    f" 之间的键从 {old.casefold()} 改为 {order}，保持其余结构不变。"
                ),
                parent_smiles=[source.smiles],
                operation="change_bond",
                operation_arguments={
                    "begin_atom_index": begin,
                    "end_atom_index": end,
                    "order": order,
                },
                oracle=OracleSpec(
                    kind="exact",
                    expected_smiles=[candidate.canonical_smiles],
                ),
                tags=[
                    *_base_tags(source, "change_bond"),
                    "local-edit",
                    "bond-order",
                ],
                source="molhands-holdout-real-molecules-v1",
            )
    raise RuntimeError(f"{source.label}: no valid bond edit was found")


def _replacement_task(
    source: RealMolecule,
    *,
    target_slugs: str,
) -> Task:
    with tempfile.TemporaryDirectory(prefix="molhands-holdout-replace-") as workdir:
        editor = MolHands(profile="general", state_dir=workdir, enforce_profile=False)
        parent = editor.register_reference(source.smiles, label="holdout:parent")
        for old_smarts, replacement in REPLACEMENT_PREFERENCES[source.domain]:
            try:
                candidates = editor.replace_substructure(
                    parent.candidate_id,
                    old_smarts=old_smarts,
                    new_fragment_smiles=replacement,
                    replace_all=False,
                    limit=100,
                )
            except MolHandsError:
                continue
            expected = sorted(
                {candidate.canonical_smiles for candidate in candidates}
            )
            if not expected:
                continue
            return Task(
                task_id=(
                    f"holdout-{source.domain}-{target_slugs}-replace"
                ),
                family="substructure_replace",
                difficulty=_difficulty(source),
                split="test",
                instruction=(
                    f"将 {_instruction_prefix(source)} 中一个匹配 {old_smarts}"
                    f" 的子结构替换为 {replacement}，保持连接关系合理。"
                ),
                parent_smiles=[source.smiles],
                operation="replace_substructure",
                operation_arguments={
                    "old_smarts": old_smarts,
                    "new_fragment_smiles": replacement,
                    "replace_all": False,
                    "limit": 100,
                },
                oracle=OracleSpec(
                    kind="exact" if len(expected) == 1 else "allowed",
                    expected_smiles=expected,
                ),
                tags=[
                    *_base_tags(source, "replace_substructure"),
                    "substructure",
                    "site-selectivity",
                ],
                source="molhands-holdout-real-molecules-v1",
            )
    raise RuntimeError(f"{source.label}: no valid replacement was found")


def _rejection_task(source: RealMolecule, *, target_slugs: str) -> Task:
    molecule = parse_molecule(source.smiles)
    invalid_index = molecule.GetNumAtoms() + 1000
    return Task(
        task_id=f"holdout-{source.domain}-{target_slugs}-reject",
        family="reject",
        difficulty=_difficulty(source),
        split="test",
        instruction=(
            f"对 {_instruction_prefix(source)} 执行 mutate_atom，令原子索引为 "
            f"{invalid_index}、新元素为 N。操作不合法时不要编造替代结构，"
            "应返回明确错误。"
        ),
        parent_smiles=[source.smiles],
        operation="mutate_atom",
        operation_arguments={
            "atom_index": invalid_index,
            "new_element": "N",
        },
        oracle=OracleSpec(
            kind="reject",
            expected_error_types=["InvalidStructureError"],
            expected_error_contains=[],
            expected_error_any_contains=[
                "outside",
                "不存在",
                "does not exist",
                "invalid atom index",
            ],
            require_error_type=False,
        ),
        tags=[
            *_base_tags(source, "mutate_atom"),
            "invalid-operation",
            "fail-closed",
        ],
        source="molhands-holdout-real-molecules-v1",
    )


def generate_test_tasks() -> list[Task]:
    sources = [_canonical_source(source) for source in REAL_MOLECULES]
    by_domain: dict[str, list[RealMolecule]] = {}
    for source in sources:
        by_domain.setdefault(source.domain, []).append(source)

    tasks: list[Task] = []
    for domain_sources in by_domain.values():
        first, second = domain_sources[:2]
        tasks.extend(
            [
                _atom_task(first, target_slugs="primary"),
                _bond_task(second, target_slugs="secondary"),
                _replacement_task(first, target_slugs="primary"),
                _rejection_task(second, target_slugs="secondary"),
            ]
        )
    audit_test_tasks(tasks)
    return tasks


def task_file_sha256(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def audit_test_tasks(tasks: list[Task]) -> dict[str, Any]:
    expected_domains = {
        "nfa",
        "tadf",
        "electrolyte",
        "natural_product",
        "sugar",
        "lipid",
        "peptide",
    }
    if len(tasks) != 28:
        raise ValueError(f"held-out split has {len(tasks)} tasks, expected 28")
    if len({task.task_id for task in tasks}) != len(tasks):
        raise ValueError("held-out task IDs are not unique")
    if {task.split for task in tasks} != {"test"}:
        raise ValueError("all held-out tasks must have split=test")

    domain_counts = {
        domain: sum(f"domain:{domain}" in task.tags for task in tasks)
        for domain in expected_domains
    }
    if set(domain_counts.values()) != {4}:
        raise ValueError(f"unexpected held-out domain balance: {domain_counts}")

    signatures = set()
    for task in tasks:
        if not task.instruction.strip():
            raise ValueError(f"{task.task_id} has no instruction")
        for smiles in task.parent_smiles:
            report = validate_smiles(smiles)
            if not report.valid or report.canonical_smiles != smiles:
                raise ValueError(f"{task.task_id} has a non-canonical parent")
        if task.oracle.kind == "reject":
            if not task.oracle.expected_error_types:
                raise ValueError(f"{task.task_id} has no rejection oracle")
        else:
            if not task.oracle.expected_smiles:
                raise ValueError(f"{task.task_id} has no target")
            for smiles in task.oracle.expected_smiles:
                report = validate_smiles(smiles)
                if not report.valid or report.canonical_smiles != smiles:
                    raise ValueError(f"{task.task_id} has a non-canonical target")
            if set(task.parent_smiles) & set(task.oracle.expected_smiles):
                raise ValueError(f"{task.task_id} target equals its parent")
        signature = (
            task.instruction,
            tuple(task.parent_smiles),
            task.oracle.kind,
            tuple(task.oracle.expected_smiles),
        )
        if signature in signatures:
            raise ValueError(f"duplicate held-out task signature: {task.task_id}")
        signatures.add(signature)

    dev_signatures = {
        (
            task.instruction,
            tuple(task.parent_smiles),
            task.oracle.kind,
            tuple(task.oracle.expected_smiles),
        )
        for task in load_tasks()
    }
    if signatures & dev_signatures:
        raise ValueError("held-out split overlaps an exact development task")
    return {
        "task_count": len(tasks),
        "families": {
            family: sum(task.family == family for task in tasks)
            for family in sorted({task.family for task in tasks})
        },
        "domains": domain_counts,
        "max_heavy_atoms": max(
            validate_smiles(smiles).heavy_atoms or 0
            for task in tasks
            for smiles in task.parent_smiles
        ),
    }


def write_test_tasks(
    path: str | Path,
    *,
    lock_path: str | Path,
    force: bool = False,
) -> dict[str, Any]:
    destination = Path(path)
    lock = Path(lock_path)
    if lock.exists() and not force:
        raise FileExistsError(f"refusing to replace frozen task lock: {lock}")
    tasks = generate_test_tasks()
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        "".join(task.model_dump_json() + "\n" for task in tasks),
        encoding="utf-8",
    )
    audit = audit_test_tasks(tasks)
    payload = {
        "schema_version": "molhands-heldout-lock.v1",
        "created_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "task_count": len(tasks),
        "task_file": destination.name,
        "sha256": task_file_sha256(destination),
        **audit,
    }
    lock.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return payload


def verify_test_tasks(
    path: str | Path,
    *,
    lock_path: str | Path,
) -> dict[str, Any]:
    tasks = load_tasks(path)
    audit = audit_test_tasks(tasks)
    lock = json.loads(Path(lock_path).read_text(encoding="utf-8"))
    actual = task_file_sha256(path)
    if actual != lock.get("sha256"):
        raise ValueError(
            f"held-out task hash changed: expected {lock.get('sha256')}, got {actual}"
        )
    return {**audit, "sha256": actual, "locked": True}
