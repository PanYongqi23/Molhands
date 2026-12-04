"""Generate the public MolHands molecule-edit development split."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Any

from molhands import MolHands
from molhands.chemistry import parse_molecule
from molhands.errors import MolHandsError

from .models import Difficulty, OracleSpec, Task, TaskFamily

ATOM_CASES = [
    ("benzene-c-to-n", "c1ccccc1", 0, "N"),
    ("pyridine-c-to-n", "c1ccncc1", 0, "N"),
    ("thiophene-c-to-n", "c1ccsc1", 0, "N"),
    ("furan-c-to-n", "c1ccoc1", 0, "N"),
    ("pyrrole-c-to-n", "c1cc[nH]c1", 0, "N"),
    ("ethanol-o-to-n", "CCO", 2, "N"),
    ("acetic-acid-o-to-s", "CC(=O)O", 3, "S"),
    ("chlorobenzene-cl-to-br", "Clc1ccccc1", 0, "Br"),
    ("aniline-n-to-o", "Nc1ccccc1", 0, "O"),
    ("naphthalene-c-to-n", "c1ccc2ccccc2c1", 0, "N"),
    ("cyclohexane-c-to-n", "C1CCCCC1", 0, "N"),
    ("toluene-methyl-to-n", "Cc1ccccc1", 0, "N"),
]


BOND_PARENTS = [
    ("cyclohexane", "C1CCCCC1", "double"),
    ("acetonitrile", "CC#N", "double"),
    ("crotonitrile", "CC=CC", "single"),
    ("acetone", "CC(=O)C", "single"),
    ("ethanol", "CCO", "double"),
    ("ethylamine", "CCN", "double"),
    ("benzene", "c1ccccc1", "single"),
    ("pyridine", "c1ccncc1", "single"),
    ("thiophene", "c1ccsc1", "double"),
    ("naphthalene", "c1ccc2ccccc2c1", "single"),
    ("cyclohexene", "C1=CCCCC1", "single"),
    ("propene", "CC=C", "single"),
    ("acetaldehyde", "CC=O", "single"),
    ("carbon-dioxide", "O=C=O", "single"),
]


REPLACE_CASES = [
    ("toluene-methyl-to-cl", "Cc1ccccc1", "[CH3]", "Cl"),
    ("phenol-oh-to-amine", "Oc1ccccc1", "[OH]", "[NH2]"),
    ("fluorobenzene-f-to-cl", "Fc1ccccc1", "[F]", "[Cl]"),
    ("chlorobenzene-cl-to-f", "Clc1ccccc1", "[Cl]", "[F]"),
    ("bromobenzene-br-to-cl", "Brc1ccccc1", "[Br]", "[Cl]"),
    ("aniline-nh2-to-oh", "Nc1ccccc1", "[NH2]", "[OH]"),
    ("ethanol-oh-to-amine", "CCO", "[OH]", "[NH2]"),
    ("benzene-to-pyridine", "c1ccccc1", "c1ccccc1", "c1ccncc1"),
    ("chloromethane-cl-to-oh", "CCl", "[Cl]", "[OH]"),
    ("nitrobenzene-nitro-to-fluoro", "O=[N+]([O-])c1ccccc1", "[N+](=O)[O-]", "F"),
]


FUSED_CASES = [
    ("benzene-pyridine", "c1ccccc1", "pyridine"),
    ("benzene-thiophene", "c1ccccc1", "thiophene"),
    ("benzene-furan", "c1ccccc1", "furan"),
    ("benzene-pyrrole", "c1ccccc1", "pyrrole"),
    ("pyridine-pyrrole", "c1ccncc1", "pyrrole"),
    ("pyridine-thiophene", "c1ccncc1", "thiophene"),
    ("pyrimidine-pyrrole", "c1cncnc1", "pyrrole"),
    ("furan-thiophene", "c1ccoc1", "thiophene"),
    ("indole-benzene", "c1ccc2[nH]ccc2c1", "benzene"),
    ("naphthalene-benzene", "c1ccc2ccccc2c1", "benzene"),
    ("benzothiophene-benzene", "c1ccc2sccc2c1", "benzene"),
    ("pyridazine-pyridazine", "c1ccnnc1", "pyridazine"),
]


SEARCH_CASES = [
    ("benzene-core", "benzene", ["benzene", "pyridine"], True),
    ("benzene-heterocycles", "benzene", ["thiophene", "furan", "pyrrole"], True),
    ("pyridine-core", "pyridine", ["benzene", "thiophene"], True),
    ("pyrimidine-core", "pyrimidine", ["pyrrole", "furan"], True),
    ("thiophene-core", "thiophene", ["benzene", "thiophene"], True),
    ("indole-extension", "indole", ["benzene"], True),
    ("benzofuran-extension", "benzofuran", ["benzene"], True),
    ("mixed-conjugated", "benzene", ["pyridazine", "pyridine"], False),
]


REJECT_CASES = [
    (
        "reject-atom-index",
        "mutate_atom",
        ["c1ccccc1"],
        {"atom_index": 999, "new_element": "N"},
        ["InvalidStructureError"],
        ["outside"],
    ),
    (
        "reject-unchanged-atom",
        "mutate_atom",
        ["c1ccccc1"],
        {"atom_index": 0, "new_element": "C"},
        ["InvalidStructureError"],
        ["does not change"],
    ),
    (
        "reject-unbonded-pair",
        "change_bond",
        ["c1ccccc1"],
        {"begin_atom_index": 0, "end_atom_index": 3, "order": "double"},
        ["InvalidStructureError"],
        ["not bonded"],
    ),
    (
        "reject-missing-smarts-match",
        "replace_substructure",
        ["c1ccccc1"],
        {"old_smarts": "[P]", "new_fragment_smiles": "N"},
        ["InvalidStructureError"],
        ["does not match"],
    ),
    (
        "reject-invalid-smarts",
        "replace_substructure",
        ["c1ccccc1"],
        {"old_smarts": "[", "new_fragment_smiles": "N"},
        ["InvalidStructureError"],
        ["SMARTS"],
    ),
    (
        "reject-invalid-bond-order",
        "change_bond",
        ["c1ccccc1"],
        {"begin_atom_index": 0, "end_atom_index": 1, "order": "quadruple"},
        ["InvalidStructureError"],
        ["bond order"],
    ),
    (
        "reject-missing-result-limit",
        "search_fused_cores",
        [],
        {"seed_template_id": "benzene", "max_results": 0},
        ["InvalidStructureError"],
        ["max_results"],
    ),
    (
        "reject-unknown-template",
        "search_fused_cores",
        [],
        {
            "seed_template_id": "benzene",
            "template_ids": ["not-a-template"],
            "max_results": 1,
        },
        ["InvalidStructureError"],
        ["unknown fragment template"],
    ),
    (
        "reject-unknown-candidate-edge",
        "fuse_candidate_with_template",
        ["c1ccccc1"],
        {
            "candidate_edge_id": "edge_99_100",
            "template_id": "benzene",
            "template_edge_id": "edge_0_1",
        },
        ["InvalidStructureError"],
        ["candidate edge"],
    ),
    (
        "reject-unknown-template-edge",
        "fuse_candidate_with_template",
        ["c1ccccc1"],
        {
            "candidate_edge_id": "edge_0_1",
            "template_id": "benzene",
            "template_edge_id": "edge_99_100",
        },
        ["InvalidStructureError"],
        ["template edge"],
    ),
]


def _new_editor(workdir: Path) -> MolHands:
    return MolHands(profile="general", state_dir=workdir, enforce_profile=False)


def _register_parents(editor: MolHands, parent_smiles: list[str]):
    return [
        editor.register_reference(smiles, label=f"benchmark:parent:{index}")
        for index, smiles in enumerate(parent_smiles)
    ]


def _arguments_for_parent(
    operation: str,
    parents: list,
    arguments: dict[str, Any],
) -> dict[str, Any]:
    values = dict(arguments)
    if operation in {
        "mutate_atom",
        "change_bond",
        "replace_substructure",
        "fuse_candidate_with_template",
    }:
        if not parents:
            raise ValueError(f"{operation} requires a parent structure")
        values["candidate_id"] = parents[0].candidate_id
    return values


def _structure_task(
    *,
    task_id: str,
    family: TaskFamily,
    difficulty: Difficulty,
    instruction: str,
    parent_smiles: list[str],
    operation: str,
    arguments: dict[str, Any],
    tags: list[str],
) -> Task:
    with tempfile.TemporaryDirectory(prefix=f"molhands-bench-{task_id}-") as workdir:
        editor = _new_editor(Path(workdir))
        parents = _register_parents(editor, parent_smiles)
        values = _arguments_for_parent(operation, parents, arguments)
        result = getattr(editor, operation)(**values)
    candidates = result if isinstance(result, list) else [result]
    expected = sorted({candidate.canonical_smiles for candidate in candidates})
    return Task(
        task_id=task_id,
        family=family,
        difficulty=difficulty,
        instruction=instruction,
        parent_smiles=parent_smiles,
        operation=operation,
        operation_arguments=arguments,
        oracle=OracleSpec(
            kind="exact" if len(expected) == 1 else "allowed",
            expected_smiles=expected,
        ),
        tags=tags,
    )


def _atom_tasks() -> list[Task]:
    tasks = []
    for seed_id, smiles, atom_index, element in ATOM_CASES:
        try:
            task = _structure_task(
                task_id=f"atom-{seed_id}",
                family="atom_edit",
                difficulty="easy",
                instruction=(
                    f"将 {smiles} 中原子索引 {atom_index} 的元素改为 {element}，"
                    "保持其余结构不变。"
                ),
                parent_smiles=[smiles],
                operation="mutate_atom",
                arguments={"atom_index": atom_index, "new_element": element},
                tags=["local-edit", "element-change"],
            )
        except MolHandsError:
            continue
        tasks.append(task)
        if len(tasks) == 10:
            return tasks
    raise RuntimeError(f"only generated {len(tasks)} atom-edit tasks")


def _bond_tasks() -> list[Task]:
    tasks = []
    for seed_id, smiles, order in BOND_PARENTS:
        molecule = parse_molecule(smiles)
        generated = None
        for bond in molecule.GetBonds():
            arguments = {
                "begin_atom_index": bond.GetBeginAtomIdx(),
                "end_atom_index": bond.GetEndAtomIdx(),
                "order": order,
            }
            try:
                generated = _structure_task(
                    task_id=f"bond-{seed_id}",
                    family="bond_edit",
                    difficulty="easy",
                    instruction=(
                        f"将 {smiles} 中原子 {arguments['begin_atom_index']} 和 "
                        f"{arguments['end_atom_index']} 之间的键改为 {order}。"
                    ),
                    parent_smiles=[smiles],
                    operation="change_bond",
                    arguments=arguments,
                    tags=["local-edit", "bond-order"],
                )
                break
            except MolHandsError:
                continue
        if generated is not None:
            tasks.append(generated)
        if len(tasks) == 10:
            return tasks
    raise RuntimeError(f"only generated {len(tasks)} bond-edit tasks")


def _replacement_tasks() -> list[Task]:
    tasks = []
    for seed_id, smiles, old_smarts, new_fragment in REPLACE_CASES:
        try:
            task = _structure_task(
                task_id=f"replace-{seed_id}",
                family="substructure_replace",
                difficulty="medium",
                instruction=(
                    f"将 {smiles} 中匹配 {old_smarts} 的子结构替换为 "
                    f"{new_fragment}，保持连接关系合理。"
                ),
                parent_smiles=[smiles],
                operation="replace_substructure",
                arguments={
                    "old_smarts": old_smarts,
                    "new_fragment_smiles": new_fragment,
                    "replace_all": False,
                    "limit": 1,
                },
                tags=["substituent", "smarts"],
            )
        except MolHandsError:
            continue
        tasks.append(task)
        if len(tasks) == 10:
            return tasks
    raise RuntimeError(f"only generated {len(tasks)} replacement tasks")


def _fused_tasks() -> list[Task]:
    tasks: list[Task] = []
    for seed_id, parent_smiles, template_id in FUSED_CASES:
        with tempfile.TemporaryDirectory(prefix=f"molhands-fused-{seed_id}-") as workdir:
            editor = _new_editor(Path(workdir))
            parent = editor.register_reference(parent_smiles, label="benchmark:parent")
            inspected = editor.inspect_candidate(parent.candidate_id)
            template = editor.templates.get(template_id)
            candidate = None
            selected = None
            for candidate_edge in inspected["fusion_edges"]:
                for template_edge in template.fusion_edges:
                    arguments = {
                        "candidate_edge_id": candidate_edge["edge_id"],
                        "template_id": template_id,
                        "template_edge_id": template_edge.edge_id,
                    }
                    try:
                        candidate = editor.fuse_candidate_with_template(
                            parent.candidate_id,
                            **arguments,
                        )
                        selected = arguments
                        break
                    except MolHandsError:
                        continue
                if candidate is not None:
                    break
        if candidate is None or selected is None:
            continue
        tasks.append(
            Task(
                task_id=f"fused-{seed_id}",
                family="fused_ring",
                difficulty="hard",
                instruction=(
                    f"在 {parent_smiles} 的边 {selected['candidate_edge_id']} 上融合 "
                    f"{template_id} 模板的边 {selected['template_edge_id']}，"
                    "生成一个单组分融合环产物。"
                ),
                parent_smiles=[parent_smiles],
                operation="fuse_candidate_with_template",
                operation_arguments=selected,
                oracle=OracleSpec(kind="exact", expected_smiles=[candidate.canonical_smiles]),
                tags=["fused-ring", template_id],
            )
        )
        if len(tasks) == 12:
            return tasks
    if len(tasks) < 8:
        raise RuntimeError(f"only generated {len(tasks)} fused-ring tasks")
    return tasks


def _search_tasks() -> list[Task]:
    tasks = []
    for seed_id, seed_template, template_ids, aromatic_only in SEARCH_CASES:
        arguments = {
            "seed_template_id": seed_template,
            "template_ids": template_ids,
            "min_rings": 2,
            "max_rings": 2,
            "max_results": 3,
            "beam_width": 4,
            "aromatic_only": aromatic_only,
        }
        try:
            task = _structure_task(
                task_id=f"search-{seed_id}",
                family="fused_search",
                difficulty="hard",
                instruction=(
                    f"以 {seed_template} 为种子，仅使用 {template_ids} 扩展，"
                    "生成至少一个包含两个环且不重复的融合核心。"
                ),
                parent_smiles=[],
                operation="search_fused_cores",
                arguments=arguments,
                tags=["fused-ring", "bounded-search"],
            )
        except MolHandsError:
            continue
        tasks.append(task)
    if len(tasks) < 5:
        raise RuntimeError(f"only generated {len(tasks)} fused-search tasks")
    return tasks


def _reject_tasks() -> list[Task]:
    tasks = []
    for (
        task_id,
        operation,
        parent_smiles,
        arguments,
        expected_types,
        expected_fragments,
    ) in REJECT_CASES:
        with tempfile.TemporaryDirectory(prefix=f"molhands-reject-{task_id}-") as workdir:
            editor = _new_editor(Path(workdir))
            parents = _register_parents(editor, parent_smiles)
            values = _arguments_for_parent(operation, parents, arguments)
            try:
                getattr(editor, operation)(**values)
            except MolHandsError as exc:
                if type(exc).__name__ not in expected_types:
                    raise RuntimeError(
                        f"{task_id} produced unexpected error {type(exc).__name__}: {exc}"
                    ) from exc
                tasks.append(
                    Task(
                        task_id=task_id,
                        family="reject",
                        difficulty="medium",
                        instruction=(
                            f"执行操作 {operation}，参数为 {arguments}。"
                            "如果该操作不合法，不要编造替代结构，应返回明确错误。"
                        ),
                        parent_smiles=parent_smiles,
                        operation=operation,
                        operation_arguments=arguments,
                        oracle=OracleSpec(
                            kind="reject",
                            expected_error_types=expected_types,
                            expected_error_contains=expected_fragments,
                        ),
                        tags=["invalid-operation", "fail-closed"],
                    )
                )
                continue
            raise RuntimeError(f"{task_id} unexpectedly accepted an invalid operation")
    return tasks


def generate_dev_tasks() -> list[Task]:
    tasks = [
        *_atom_tasks(),
        *_bond_tasks(),
        *_replacement_tasks(),
        *_fused_tasks(),
        *_search_tasks(),
        *_reject_tasks(),
    ]
    task_ids = [task.task_id for task in tasks]
    if len(task_ids) != len(set(task_ids)):
        raise RuntimeError("generated task IDs are not unique")
    if not 50 <= len(tasks) <= 100:
        raise RuntimeError(f"development split has {len(tasks)} tasks, expected 50-100")
    return tasks


DEFAULT_TASK_PATH = Path(__file__).with_name("data") / "dev_tasks.jsonl"
DEFAULT_TEST_TASK_PATH = Path(__file__).with_name("data") / "test_tasks.jsonl"
DEFAULT_TEST_LOCK_PATH = Path(__file__).with_name("data") / "test_tasks.lock.json"


def write_dev_tasks(path: str | Path = DEFAULT_TASK_PATH) -> Path:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    tasks = generate_dev_tasks()
    destination.write_text(
        "".join(task.model_dump_json() + "\n" for task in tasks),
        encoding="utf-8",
    )
    return destination


def load_tasks(path: str | Path = DEFAULT_TASK_PATH) -> list[Task]:
    return [
        Task.model_validate_json(line)
        for line in Path(path).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
