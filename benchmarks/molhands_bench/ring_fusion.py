"""Frozen ring-fusion holdout derived from edge-aware template operations."""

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
class RingFusionCase:
    slug: str
    parent_smiles: str
    template_id: str
    edge_kind: str


RING_FUSION_CASES = [
    RingFusionCase(
        "triazine124-imidazole-c-n",
        "c1cnncn1",
        "imidazole",
        "c-n",
    ),
    RingFusionCase(
        "pyridine-imidazole-c-n",
        "c1ccncc1",
        "imidazole",
        "c-n",
    ),
    RingFusionCase(
        "pyridine-pyrazole-c-n",
        "c1ccncc1",
        "pyrazole",
        "c-n",
    ),
    RingFusionCase(
        "pyridazine-pyridazine-n-n",
        "c1ccnnc1",
        "pyridazine",
        "n-n",
    ),
    RingFusionCase(
        "pyridazine-triazine124-n-n",
        "c1ccnnc1",
        "triazine-124",
        "n-n",
    ),
    RingFusionCase(
        "quinoline-pyridine-c-c",
        "c1ccc2ncccc2c1",
        "pyridine",
        "c-c",
    ),
    RingFusionCase(
        "isoquinoline-thiophene-c-c",
        "c1ccc2cnccc2c1",
        "thiophene",
        "c-c",
    ),
    RingFusionCase(
        "carbazole-benzene-c-c",
        "c1ccc2c(c1)[nH]c1ccccc12",
        "benzene",
        "c-c",
    ),
    RingFusionCase(
        "dibenzothiophene-thiophene-c-c",
        "c1ccc2c(c1)sc1ccccc12",
        "thiophene",
        "c-c",
    ),
    RingFusionCase(
        "anthracene-pyrrole-c-c",
        "c1ccc2cc3ccccc3cc2c1",
        "pyrrole",
        "c-c",
    ),
    RingFusionCase(
        "phenanthrene-furan-c-c",
        "c1ccc2c(c1)ccc1ccccc12",
        "furan",
        "c-c",
    ),
    RingFusionCase(
        "benzofuran-pyridine-c-c",
        "c1ccc2occc2c1",
        "pyridine",
        "c-c",
    ),
]
DEFAULT_RING_FUSION_TASK_PATH = (
    Path(__file__).with_name("data") / "test_ring_fusion_tasks.jsonl"
)
DEFAULT_RING_FUSION_LOCK_PATH = (
    Path(__file__).with_name("data") / "test_ring_fusion_tasks.lock.json"
)


def _edge_kind(edge: FusionEdge) -> str:
    return "-".join(atom.casefold() for atom in edge.atoms)


def _edge_score(candidate: FusionEdge, template: FusionEdge, kind: str) -> int:
    if kind == "c-n":
        return (
            0
            if set(candidate.atoms) == set(template.atoms) == {"C", "N"}
            else 1
        )
    return 0 if _edge_kind(candidate) == kind == _edge_kind(template) else 1


def _generate_case(case: RingFusionCase) -> Task:
    parent_smiles = canonicalize(parse_molecule(case.parent_smiles))
    with tempfile.TemporaryDirectory(
        prefix=f"molhands-ring-fusion-{case.slug}-"
    ) as workdir:
        editor = MolHands(
            profile="general",
            state_dir=Path(workdir),
            enforce_profile=False,
        )
        parent = editor.register_reference(
            parent_smiles,
            label=f"ring-fusion-test:{case.slug}",
        )
        candidate_edges = [
            edge
            for edge, _ in editor.templates.unique_fusion_edges(parent_smiles)
        ]
        template = editor.templates.get(case.template_id)
        attempts = sorted(
            (
                (_edge_score(candidate, extension, case.edge_kind), candidate, extension)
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
                task_id=f"ring-fusion-{case.slug}",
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
                    "ring-fusion",
                    "functional-edit",
                    f"template:{case.template_id}",
                    f"fusion-edge:{case.edge_kind}",
                ],
                source="molhands-ring-fusion-holdout-v1",
            )
    raise RuntimeError(
        f"{case.slug}: no valid {case.edge_kind} template fusion was found"
    )


def generate_ring_fusion_tasks() -> list[Task]:
    tasks = [_generate_case(case) for case in RING_FUSION_CASES]
    audit_ring_fusion_tasks(tasks)
    return tasks


def audit_ring_fusion_tasks(tasks: list[Task]) -> dict[str, Any]:
    if len(tasks) != len(RING_FUSION_CASES):
        raise ValueError(
            f"ring-fusion split has {len(tasks)} tasks, "
            f"expected {len(RING_FUSION_CASES)}"
        )
    if len({task.task_id for task in tasks}) != len(tasks):
        raise ValueError("ring-fusion task IDs are not unique")
    if {task.family for task in tasks} != {"fused_ring"}:
        raise ValueError("ring-fusion split contains a non-fusion task")
    edge_kinds = {
        tag.split(":", 1)[1]
        for task in tasks
        for tag in task.tags
        if tag.startswith("fusion-edge:")
    }
    if not {"c-c", "c-n", "n-n"}.issubset(edge_kinds):
        raise ValueError(f"ring-fusion edge coverage is incomplete: {edge_kinds}")

    signatures = set()
    for task in tasks:
        if task.oracle.kind != "exact" or len(task.oracle.expected_smiles) != 1:
            raise ValueError(f"{task.task_id} must have one exact target")
        parent = validate_smiles(task.parent_smiles[0])
        target = validate_smiles(task.oracle.expected_smiles[0])
        if not parent.valid or not target.valid:
            raise ValueError(f"{task.task_id} contains an invalid structure")
        if (target.ring_count or 0) <= (parent.ring_count or 0):
            raise ValueError(f"{task.task_id} did not add a ring")
        signature = (
            task.instruction,
            tuple(task.parent_smiles),
            tuple(task.oracle.expected_smiles),
        )
        if signature in signatures:
            raise ValueError(f"duplicate ring-fusion task: {task.task_id}")
        signatures.add(signature)

    dev_signatures = {
        (
            task.instruction,
            tuple(task.parent_smiles),
            tuple(task.oracle.expected_smiles),
        )
        for task in load_tasks()
    }
    if signatures & dev_signatures:
        raise ValueError("ring-fusion split overlaps a development task")
    return {
        "task_count": len(tasks),
        "families": {"fused_ring": len(tasks)},
        "edge_kinds": dict(
            sorted(
                (kind, sum(f"fusion-edge:{kind}" in task.tags for task in tasks))
                for kind in edge_kinds
            )
        ),
        "templates": sorted(
            task.operation_arguments["template_id"] for task in tasks
        ),
    }


def ring_fusion_task_sha256(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_ring_fusion_tasks(
    path: str | Path,
    *,
    lock_path: str | Path,
    force: bool = False,
) -> dict[str, Any]:
    destination = Path(path)
    lock = Path(lock_path)
    if lock.exists() and not force:
        raise FileExistsError(f"refusing to replace frozen task lock: {lock}")
    tasks = generate_ring_fusion_tasks()
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        "".join(task.model_dump_json() + "\n" for task in tasks),
        encoding="utf-8",
    )
    audit = audit_ring_fusion_tasks(tasks)
    payload = {
        "schema_version": "molhands-ring-fusion-lock.v1",
        "created_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "task_file": destination.name,
        "sha256": ring_fusion_task_sha256(destination),
        **audit,
    }
    lock.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return payload


def verify_ring_fusion_tasks(
    path: str | Path,
    *,
    lock_path: str | Path,
) -> dict[str, Any]:
    tasks = load_tasks(path)
    audit = audit_ring_fusion_tasks(tasks)
    lock = json.loads(Path(lock_path).read_text(encoding="utf-8"))
    actual = ring_fusion_task_sha256(path)
    if actual != lock.get("sha256"):
        raise ValueError(
            "ring-fusion task hash changed: "
            f"expected {lock.get('sha256')}, got {actual}"
        )
    return {**audit, "sha256": actual, "locked": True}
