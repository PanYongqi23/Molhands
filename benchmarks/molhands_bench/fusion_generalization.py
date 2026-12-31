"""Frozen fused-ring construction generalization suite.

The 18 tasks retain the same operation contract as the primary ring-fusion
holdout while introducing new parent skeletons and template combinations.  The
suite is intentionally separate from the 70-task publication matrix so the
original results and task hashes remain unchanged.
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
from molhands.chemistry import canonicalize, parse_molecule, validate_smiles
from molhands.errors import MolHandsError
from molhands.templates import FusionEdge

from .models import OracleSpec, Task
from .tasks import load_tasks


@dataclass(frozen=True)
class FusionGeneralizationCase:
    slug: str
    parent_smiles: str
    template_id: str
    edge_kind: str


GENERALIZATION_CASES = [
    FusionGeneralizationCase(
        "triazine135-pyrrole-c-n",
        "c1ncncn1",
        "pyrrole",
        "c-n",
    ),
    FusionGeneralizationCase(
        "triazine135-imidazole-c-n",
        "c1ncncn1",
        "imidazole",
        "c-n",
    ),
    FusionGeneralizationCase(
        "triazine135-pyrazole-c-n",
        "c1ncncn1",
        "pyrazole",
        "c-n",
    ),
    FusionGeneralizationCase(
        "triazine124-pyridazine-n-n",
        "c1cnncn1",
        "pyridazine",
        "n-n",
    ),
    FusionGeneralizationCase(
        "triazine124-tetrazole-n-n",
        "c1cnncn1",
        "tetrazole",
        "n-n",
    ),
    FusionGeneralizationCase(
        "tetrazole-triazole123-n-n",
        "c1nn[nH]n1",
        "triazole-123",
        "n-n",
    ),
    FusionGeneralizationCase(
        "tetrazole-imidazole-c-n",
        "c1nn[nH]n1",
        "imidazole",
        "c-n",
    ),
    FusionGeneralizationCase(
        "triazole124-pyridine-c-n",
        "c1ncn[nH]1",
        "pyridine",
        "c-n",
    ),
    FusionGeneralizationCase(
        "phenylpyridine-thiophene-c-c",
        "c1ccc(-c2ccccn2)cc1",
        "thiophene",
        "c-c",
    ),
    FusionGeneralizationCase(
        "oxadiazole134-imidazole-c-n",
        "c1nnco1",
        "imidazole",
        "c-n",
    ),
    FusionGeneralizationCase(
        "oxadiazole134-indole-c-n",
        "c1nnco1",
        "indole",
        "c-n",
    ),
    FusionGeneralizationCase(
        "thiadiazole134-imidazole-c-n",
        "c1nncs1",
        "imidazole",
        "c-n",
    ),
    FusionGeneralizationCase(
        "thiadiazole134-indole-c-n",
        "c1nncs1",
        "indole",
        "c-n",
    ),
    FusionGeneralizationCase(
        "isothiazole125-imidazole-c-n",
        "c1nsnc1",
        "imidazole",
        "c-n",
    ),
    FusionGeneralizationCase(
        "pyrimidine-thiophene-c-c",
        "c1cncnc1",
        "thiophene",
        "c-c",
    ),
    FusionGeneralizationCase(
        "pyrazine-furan-c-c",
        "c1cnccn1",
        "furan",
        "c-c",
    ),
    FusionGeneralizationCase(
        "thiophene-pyridine-c-c",
        "c1ccsc1",
        "pyridine",
        "c-c",
    ),
    FusionGeneralizationCase(
        "biphenyl-pyrimidine-c-c",
        "c1ccc(-c2ccccc2)cc1",
        "pyrimidine",
        "c-c",
    ),
]

DEFAULT_FUSION_GENERALIZATION_TASK_PATH = (
    Path(__file__).with_name("data")
    / "test_fusion_generalization_tasks.jsonl"
)
DEFAULT_FUSION_GENERALIZATION_LOCK_PATH = (
    Path(__file__).with_name("data")
    / "test_fusion_generalization_tasks.lock.json"
)


def _edge_kind(edge: FusionEdge) -> str:
    return "-".join(atom.casefold() for atom in edge.atoms)


def _edge_score(
    candidate: FusionEdge,
    template: FusionEdge,
    kind: str,
) -> int:
    if kind == "c-n":
        return (
            0
            if set(candidate.atoms) == set(template.atoms) == {"C", "N"}
            else 1
        )
    return 0 if _edge_kind(candidate) == kind == _edge_kind(template) else 1


def _generate_case(case: FusionGeneralizationCase) -> Task:
    parent_smiles = canonicalize(parse_molecule(case.parent_smiles))
    with tempfile.TemporaryDirectory(
        prefix=f"molhands-fusion-generalization-{case.slug}-"
    ) as workdir:
        editor = MolHands(
            profile="general",
            state_dir=Path(workdir),
            enforce_profile=False,
        )
        parent = editor.register_reference(
            parent_smiles,
            label=f"fusion-generalization:{case.slug}",
        )
        candidate_edges = [
            edge
            for edge, _ in editor.templates.unique_fusion_edges(parent_smiles)
        ]
        template = editor.templates.get(case.template_id)
        attempts = sorted(
            (
                (
                    _edge_score(candidate, extension, case.edge_kind),
                    candidate,
                    extension,
                )
                for candidate in candidate_edges
                for extension in template.fusion_edges
            ),
            key=lambda item: (
                item[0],
                item[1].edge_id,
                item[2].edge_id,
            ),
        )
        for score, candidate_edge, template_edge in attempts:
            if score != 0:
                continue
            arguments = {
                "candidate_edge_id": candidate_edge.edge_id,
                "template_id": case.template_id,
                "template_edge_id": template_edge.edge_id,
            }
            try:
                candidate = editor.fuse_candidate_with_template(
                    parent.candidate_id,
                    **arguments,
                )
            except MolHandsError:
                continue
            return Task(
                task_id=f"fusion-generalization-{case.slug}",
                family="fused_ring",
                difficulty="hard",
                split="test",
                instruction=(
                    f"将 {parent_smiles} 的融合边 "
                    f"{candidate_edge.edge_id}（{'-'.join(candidate_edge.atoms)}）"
                    f" 与 {template.name} 模板的融合边 {template_edge.edge_id}"
                    f"（{'-'.join(template_edge.atoms)}）融合，生成一个单组分"
                    "融合环产物，保持所有环原子为 sp2。"
                ),
                parent_smiles=[parent_smiles],
                operation="fuse_candidate_with_template",
                operation_arguments=arguments,
                oracle=OracleSpec(
                    kind="exact",
                    expected_smiles=[candidate.canonical_smiles],
                ),
                tags=[
                    "fusion-generalization",
                    "ring-fusion",
                    "new-parent-scaffold",
                    f"template:{case.template_id}",
                    f"fusion-edge:{case.edge_kind}",
                ],
                source="molhands-fusion-generalization-v1",
            )
    raise RuntimeError(
        f"{case.slug}: no valid {case.edge_kind} template fusion was found"
    )


def generate_fusion_generalization_tasks() -> list[Task]:
    tasks = [_generate_case(case) for case in GENERALIZATION_CASES]
    audit_fusion_generalization_tasks(tasks)
    return tasks


def audit_fusion_generalization_tasks(tasks: list[Task]) -> dict[str, Any]:
    if len(tasks) != len(GENERALIZATION_CASES):
        raise ValueError(
            f"fusion-generalization split has {len(tasks)} tasks, "
            f"expected {len(GENERALIZATION_CASES)}"
        )
    if len({task.task_id for task in tasks}) != len(tasks):
        raise ValueError("fusion-generalization task IDs are not unique")
    if {task.family for task in tasks} != {"fused_ring"}:
        raise ValueError(
            "fusion-generalization split contains a non-fusion task"
        )
    edge_kinds = {
        tag.split(":", 1)[1]
        for task in tasks
        for tag in task.tags
        if tag.startswith("fusion-edge:")
    }
    if not {"c-c", "c-n", "n-n"}.issubset(edge_kinds):
        raise ValueError(
            "fusion-generalization edge coverage is incomplete: "
            f"{edge_kinds}"
        )
    unique_parents = {
        task.parent_smiles[0] for task in tasks if task.parent_smiles
    }
    if len(unique_parents) < 12:
        raise ValueError(
            "fusion-generalization split must span at least 12 parent "
            f"structures, got {len(unique_parents)}"
        )

    signatures = set()
    parent_template_pairs = set()
    for task in tasks:
        if task.oracle.kind != "exact" or len(task.oracle.expected_smiles) != 1:
            raise ValueError(f"{task.task_id} must have one exact target")
        parent = validate_smiles(task.parent_smiles[0])
        target = validate_smiles(task.oracle.expected_smiles[0])
        if not parent.valid or not target.valid:
            raise ValueError(f"{task.task_id} contains an invalid structure")
        if (target.ring_count or 0) <= (parent.ring_count or 0):
            raise ValueError(f"{task.task_id} did not add a ring")
        parent_template_pair = (
            task.parent_smiles[0],
            str(task.operation_arguments["template_id"]),
        )
        if parent_template_pair in parent_template_pairs:
            raise ValueError(
                f"duplicate parent-template pair: {task.task_id}"
            )
        parent_template_pairs.add(parent_template_pair)
        signature = (
            task.instruction,
            tuple(task.parent_smiles),
            tuple(task.oracle.expected_smiles),
        )
        if signature in signatures:
            raise ValueError(
                f"duplicate fusion-generalization task: {task.task_id}"
            )
        signatures.add(signature)

    return {
        "task_count": len(tasks),
        "families": {"fused_ring": len(tasks)},
        "unique_parents": len(unique_parents),
        "unique_templates": len(
            {
                str(task.operation_arguments["template_id"])
                for task in tasks
            }
        ),
        "edge_kinds": dict(
            sorted(
                (
                    kind,
                    sum(f"fusion-edge:{kind}" in task.tags for task in tasks),
                )
                for kind in edge_kinds
            )
        ),
        "templates": sorted(
            str(task.operation_arguments["template_id"])
            for task in tasks
        ),
    }


def fusion_generalization_task_sha256(
    path: str | Path,
) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_fusion_generalization_tasks(
    path: str | Path,
    *,
    lock_path: str | Path,
    force: bool = False,
) -> dict[str, Any]:
    destination = Path(path)
    lock = Path(lock_path)
    if lock.exists() and not force:
        raise FileExistsError(
            f"refusing to replace frozen task lock: {lock}"
        )
    tasks = generate_fusion_generalization_tasks()
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        "".join(task.model_dump_json() + "\n" for task in tasks),
        encoding="utf-8",
    )
    audit = audit_fusion_generalization_tasks(tasks)
    payload = {
        "schema_version": "molhands-fusion-generalization-lock.v1",
        "created_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "task_file": destination.name,
        "sha256": fusion_generalization_task_sha256(destination),
        **audit,
    }
    lock.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True)
        + "\n",
        encoding="utf-8",
    )
    return payload


def verify_fusion_generalization_tasks(
    path: str | Path,
    *,
    lock_path: str | Path,
) -> dict[str, Any]:
    tasks = load_tasks(path)
    audit = audit_fusion_generalization_tasks(tasks)
    lock = json.loads(Path(lock_path).read_text(encoding="utf-8"))
    actual = fusion_generalization_task_sha256(path)
    if actual != lock.get("sha256"):
        raise ValueError(
            "fusion-generalization task hash changed: "
            f"expected {lock.get('sha256')}, got {actual}"
        )
    return {**audit, "sha256": actual, "locked": True}
