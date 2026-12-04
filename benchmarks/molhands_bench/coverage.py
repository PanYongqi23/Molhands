"""Unified frozen matrix covering every stable evaluated edit family."""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from .holdout import verify_test_tasks
from .models import Task
from .multistep import (
    DEFAULT_MULTISTEP_LOCK_PATH,
    DEFAULT_MULTISTEP_TASK_PATH,
    verify_multistep_tasks,
)
from .ring_fusion import (
    DEFAULT_RING_FUSION_LOCK_PATH,
    DEFAULT_RING_FUSION_TASK_PATH,
    verify_ring_fusion_tasks,
)
from .stereochemistry import (
    DEFAULT_STEREO_LOCK_PATH,
    DEFAULT_STEREO_TASK_PATH,
    verify_stereo_tasks,
)
from .tasks import (
    DEFAULT_TEST_LOCK_PATH,
    DEFAULT_TEST_TASK_PATH,
    load_tasks,
)

EXPECTED_FAMILIES = {
    "atom_edit": 7,
    "bond_edit": 7,
    "fused_ring": 12,
    "multistep": 15,
    "reject": 7,
    "stereo_edit": 15,
    "substructure_replace": 7,
}

EXPECTED_MODELS = {
    "DeepSeek-V4.1-Flash",
    "GLM-4-FlashX",
    "Qwen3.8-Flash",
    "gpt-5.5",
    "gpt-5.6-luna",
}

EXPECTED_ARMS = {
    "freeform",
    "checked",
    "rdkit_code",
    "rdkit_mcp",
    "molhands",
}

SOURCE_SPLITS = (
    (DEFAULT_TEST_TASK_PATH, DEFAULT_TEST_LOCK_PATH),
    (DEFAULT_RING_FUSION_TASK_PATH, DEFAULT_RING_FUSION_LOCK_PATH),
    (DEFAULT_STEREO_TASK_PATH, DEFAULT_STEREO_LOCK_PATH),
    (DEFAULT_MULTISTEP_TASK_PATH, DEFAULT_MULTISTEP_LOCK_PATH),
)

DEFAULT_COVERAGE_TASK_PATH = (
    Path(__file__).with_name("data") / "test_coverage_tasks.jsonl"
)
DEFAULT_COVERAGE_LOCK_PATH = (
    Path(__file__).with_name("data") / "test_coverage_tasks.lock.json"
)


def load_coverage_tasks() -> list[Task]:
    tasks: list[Task] = []
    for path, _lock in SOURCE_SPLITS:
        tasks.extend(load_tasks(path))
    return tasks


def audit_coverage_tasks(tasks: list[Task]) -> dict[str, Any]:
    families: dict[str, int] = {}
    for task in tasks:
        families[task.family] = families.get(task.family, 0) + 1
    if families != EXPECTED_FAMILIES:
        raise ValueError(
            f"coverage family counts differ: expected {EXPECTED_FAMILIES}, got {families}"
        )
    task_ids = [task.task_id for task in tasks]
    if len(set(task_ids)) != len(task_ids):
        raise ValueError("coverage task IDs are not unique")
    if len(tasks) != sum(EXPECTED_FAMILIES.values()):
        raise ValueError("coverage task file has an unexpected size")
    return {
        "task_count": len(tasks),
        "families": families,
        "source_splits": [path.name for path, _lock in SOURCE_SPLITS],
        "task_set_sha256": hashlib.sha256(
            "\n".join(
                json.dumps(task.model_dump(mode="json"), sort_keys=True)
                for task in tasks
            ).encode("utf-8")
        ).hexdigest(),
    }


def coverage_task_sha256(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest().lower()


def write_coverage_tasks(
    path: str | Path = DEFAULT_COVERAGE_TASK_PATH,
    *,
    lock_path: str | Path = DEFAULT_COVERAGE_LOCK_PATH,
    force: bool = False,
) -> dict[str, Any]:
    destination = Path(path)
    lock_destination = Path(lock_path)
    if destination.exists() and not force:
        raise FileExistsError(f"coverage task file already exists: {destination}")

    verify_test_tasks(DEFAULT_TEST_TASK_PATH, lock_path=DEFAULT_TEST_LOCK_PATH)
    verify_ring_fusion_tasks(
        DEFAULT_RING_FUSION_TASK_PATH,
        lock_path=DEFAULT_RING_FUSION_LOCK_PATH,
    )
    verify_stereo_tasks(
        DEFAULT_STEREO_TASK_PATH,
        lock_path=DEFAULT_STEREO_LOCK_PATH,
    )
    verify_multistep_tasks(
        DEFAULT_MULTISTEP_TASK_PATH,
        lock_path=DEFAULT_MULTISTEP_LOCK_PATH,
    )

    tasks = load_coverage_tasks()
    audit = audit_coverage_tasks(tasks)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        "".join(task.model_dump_json() + "\n" for task in tasks),
        encoding="utf-8",
    )
    lock = {
        "schema_version": "molhands-coverage-lock.v1",
        "created_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "task_file": destination.name,
        "file_sha256": coverage_task_sha256(destination),
        **audit,
    }
    lock_destination.write_text(
        json.dumps(lock, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return lock


def verify_coverage_tasks(
    path: str | Path = DEFAULT_COVERAGE_TASK_PATH,
    *,
    lock_path: str | Path = DEFAULT_COVERAGE_LOCK_PATH,
) -> dict[str, Any]:
    tasks = load_tasks(path)
    audit = audit_coverage_tasks(tasks)
    lock = json.loads(Path(lock_path).read_text(encoding="utf-8"))
    actual = coverage_task_sha256(path)
    if actual != lock["file_sha256"]:
        raise ValueError(
            f"coverage file hash changed: expected {lock['file_sha256']}, got {actual}"
        )
    if audit["task_set_sha256"] != lock["task_set_sha256"]:
        raise ValueError("coverage canonical task-set hash changed")
    if int(lock["task_count"]) != len(tasks):
        raise ValueError("coverage lock task count does not match the task file")
    return {**audit, "file_sha256": actual}


def write_coverage_matrix(
    run_paths: list[str | Path],
    output: str | Path,
    *,
    task_path: str | Path = DEFAULT_COVERAGE_TASK_PATH,
    lock_path: str | Path = DEFAULT_COVERAGE_LOCK_PATH,
) -> dict[str, Any]:
    """Verify the model x family x arm matrix and write a compact report."""

    audit = verify_coverage_tasks(task_path, lock_path=lock_path)
    expected_per_family = {
        family: count for family, count in EXPECTED_FAMILIES.items()
    }
    rows: list[dict[str, Any]] = []
    seen_models: set[str] = set()
    for path_value in run_paths:
        path = Path(path_value)
        payload = json.loads(path.read_text(encoding="utf-8"))
        manifest = payload["manifest"]
        model = str(manifest["model"])
        seen_models.add(model)
        if manifest.get("task_set_sha256") != audit["task_set_sha256"]:
            raise ValueError(f"{path}: task hash does not match coverage lock")
        for run in payload["runs"]:
            rows.append(
                {
                    "model": model,
                    "arm": run["arm"],
                    "family": run["family"],
                    "task_id": run["task_id"],
                    "success": bool(run["evaluation"]["semantic_success"]),
                }
            )

    if seen_models != EXPECTED_MODELS:
        raise ValueError(
            f"coverage models differ: expected {sorted(EXPECTED_MODELS)}, "
            f"got {sorted(seen_models)}"
        )
    model_by_arm_family: dict[tuple[str, str, str], dict[str, int]] = {}
    for row in rows:
        key = (row["model"], row["arm"], row["family"])
        summary = model_by_arm_family.setdefault(key, {"success": 0, "total": 0})
        summary["success"] += int(row["success"])
        summary["total"] += 1

    expected_cells = len(EXPECTED_MODELS) * len(EXPECTED_ARMS)
    for model in EXPECTED_MODELS:
        for arm in EXPECTED_ARMS:
            for family, expected_total in expected_per_family.items():
                summary = model_by_arm_family.get((model, arm, family))
                if summary is None or summary["total"] != expected_total:
                    raise ValueError(
                        f"coverage cell {model}/{arm}/{family} is incomplete"
                    )
    if len(model_by_arm_family) != expected_cells * len(expected_per_family):
        raise ValueError("coverage matrix contains unexpected cells")

    lines = [
        "# All-feature model coverage",
        "",
        f"Tasks: {audit['task_count']}",
        f"Task-set SHA-256: `{audit['task_set_sha256']}`",
        "",
        "## MolHands by task family",
        "",
        "| Model | Atom | Bond | Replace | Reject | Fusion | Stereo | Multistep | Overall |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    family_order = [
        "atom_edit",
        "bond_edit",
        "substructure_replace",
        "reject",
        "fused_ring",
        "stereo_edit",
        "multistep",
    ]
    for model in sorted(EXPECTED_MODELS):
        cells = []
        overall_success = 0
        overall_total = 0
        for family in family_order:
            summary = model_by_arm_family[(model, "molhands", family)]
            cells.append(f"{summary['success']}/{summary['total']}")
            overall_success += summary["success"]
            overall_total += summary["total"]
        lines.append(
            f"| `{model}` | " + " | ".join(cells) + f" | {overall_success}/{overall_total} |"
        )

    lines.extend(
        [
            "",
            "## All arms",
            "",
            "| Model | Freeform | Checked | RDKit code | Generic MCP | MolHands |",
            "| --- | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    arm_order = ["freeform", "checked", "rdkit_code", "rdkit_mcp", "molhands"]
    for model in sorted(EXPECTED_MODELS):
        cells = []
        for arm in arm_order:
            success = sum(
                model_by_arm_family[(model, arm, family)]["success"]
                for family in family_order
            )
            total = sum(
                model_by_arm_family[(model, arm, family)]["total"]
                for family in family_order
            )
            cells.append(f"{success}/{total}")
        lines.append(f"| `{model}` | " + " | ".join(cells) + " |")

    for family, label in (
        ("fused_ring", "Ring fusion"),
        ("stereo_edit", "Stereochemistry"),
        ("multistep", "Multistep"),
    ):
        lines.extend(
            [
                "",
                f"## {label} by arm",
                "",
                "| Model | Freeform | Checked | RDKit code | Generic MCP | MolHands |",
                "| --- | ---: | ---: | ---: | ---: | ---: |",
            ]
        )
        for model in sorted(EXPECTED_MODELS):
            cells = []
            for arm in arm_order:
                summary = model_by_arm_family[(model, arm, family)]
                cells.append(f"{summary['success']}/{summary['total']}")
            lines.append(f"| `{model}` | " + " | ".join(cells) + " |")

    lines.extend(
        [
            "",
            "Every listed model has five arms across all seven task families.",
            "This covers local atom/bond/replacement edits, safe rejection,",
            "template-edge ring fusion, tetrahedral stereochemistry, and",
            "two/three-step candidate chaining.",
            "",
        ]
    )
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text("\n".join(lines), encoding="utf-8")
    return {
        "models": sorted(seen_models),
        "arms": sorted(EXPECTED_ARMS),
        "families": audit["families"],
        "task_count": audit["task_count"],
        "output": str(destination),
    }
