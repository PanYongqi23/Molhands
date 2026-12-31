"""Build and analyze the public-data edit-to-record downstream experiment.

Tasks are derived from acceptors with experimental PCE values in OPV-DB v2.0
(CC BY 4.0).  For each task, a measured target is transformed by one inverse
element mutation to create a valid parent.  The model must recover the exact
target from the parent.  The returned structure is then used to query the
public acceptor record table:

* the exact target retrieves the intended PCE record;
* another known acceptor retrieves the wrong molecule's PCE;
* an unknown structure retrieves no experimental record.

This is a consequence test, not an independent accuracy metric:
``correct_record`` is algebraically coupled to exact edit success.  Its value
is showing how valid-but-wrong edits become wrong or missing downstream data.
"""

from __future__ import annotations

import argparse
import bisect
import csv
import hashlib
import json
import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from statistics import fmean
from typing import Any

from rdkit import Chem, RDLogger

from molhands.chemistry import validate_smiles

from .model_experiment import task_set_sha256
from .models import OracleSpec, Submission, Task
from .tasks import load_tasks

RDLogger.DisableLog("rdApp.*")

DATA_DIR = Path(__file__).with_name("data")
DEFAULT_PUBLIC_TASK_PATH = DATA_DIR / "test_public_downstream_tasks.jsonl"
DEFAULT_PUBLIC_LOCK_PATH = DATA_DIR / "test_public_downstream_tasks.lock.json"
DEFAULT_PUBLIC_CATALOG_PATH = DATA_DIR / "public_opvdb_v2_0_0_catalog.json"

SOURCE_URL = "https://doi.org/10.5281/zenodo.23951239"
SOURCE_LICENSE = "CC BY 4.0"
DISPLAY_ARM_LABELS = {
    "freeform": "Free-form SMILES",
    "checked": "Checked SMILES",
    "rdkit_code": "RDKit code",
    "rdkit_mcp": "Generic RDKit MCP",
    "typed_tools": "MolHands, short labels",
    "molhands": "MolHands, persistent IDs",
}


@dataclass(frozen=True)
class EditClass:
    slug: str
    target_element: str
    parent_element: str
    site_kind: str


EDIT_CLASSES = (
    EditClass("cl_to_f", "F", "Cl", "terminal_halogen"),
    EditClass("f_to_cl", "Cl", "F", "terminal_halogen"),
    EditClass("cl_to_br", "Br", "Cl", "terminal_halogen"),
    EditClass("o_to_s", "S", "O", "aromatic_five_membered"),
    EditClass("s_to_o", "O", "S", "aromatic_five_membered"),
)


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _canonical(smiles: str) -> str | None:
    try:
        molecule = Chem.MolFromSmiles(smiles)
        if molecule is None:
            return None
        return Chem.MolToSmiles(molecule, canonical=True)
    except (RuntimeError, ValueError):
        return None


def _load_opvdb_csv(path: Path) -> tuple[dict[str, dict[str, Any]], list[float]]:
    rows: dict[str, dict[str, Any]] = defaultdict(
        lambda: {"pce_values": [], "row_ids": [], "dois": []}
    )
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            raw_smiles = str(row.get("acceptor_smiles") or "").strip()
            if not raw_smiles:
                continue
            try:
                pce = float(row.get("pce") or "nan")
            except ValueError:
                continue
            if not math.isfinite(pce) or pce < 0 or pce > 30:
                continue
            canonical = _canonical(raw_smiles)
            if canonical is None:
                continue
            molecule = Chem.MolFromSmiles(canonical)
            if (
                molecule is None
                or len(Chem.GetMolFrags(molecule)) != 1
                or any(atom.GetNumRadicalElectrons() for atom in molecule.GetAtoms())
            ):
                continue
            entry = rows[canonical]
            entry["pce_values"].append(pce)
            row_id = str(row.get("id") or "").strip()
            if row_id:
                entry["row_ids"].append(row_id)
            doi = str(row.get("doi_norm") or row.get("doi") or "").strip()
            if doi:
                entry["dois"].append(doi)

    catalog: dict[str, dict[str, Any]] = {}
    for canonical, entry in sorted(rows.items()):
        catalog[canonical] = {
            "pce_max_percent": max(entry["pce_values"]),
            "association_count": len(entry["pce_values"]),
            "row_ids": sorted(set(entry["row_ids"])),
            "dois": sorted(set(entry["dois"])),
        }
    pce_values = sorted(
        float(entry["pce_max_percent"]) for entry in catalog.values()
    )
    return catalog, pce_values


def _quartiles(values: list[float]) -> list[float]:
    if len(values) < 4:
        return []
    return [
        values[int(0.25 * (len(values) - 1))],
        values[int(0.50 * (len(values) - 1))],
        values[int(0.75 * (len(values) - 1))],
    ]


def _quartile_index(value: float, quartiles: list[float]) -> int:
    return min(bisect.bisect_right(quartiles, value), 3)


def _eligible_atoms(
    molecule: Chem.Mol,
    edit_class: EditClass,
) -> list[int]:
    output = []
    rings = molecule.GetRingInfo()
    for atom in molecule.GetAtoms():
        if (
            atom.GetSymbol() != edit_class.target_element
            or atom.GetFormalCharge() != 0
        ):
            continue
        if edit_class.site_kind == "terminal_halogen":
            if atom.GetDegree() == 1:
                output.append(atom.GetIdx())
        elif edit_class.site_kind == "aromatic_five_membered" and (
            atom.GetIsAromatic()
            and atom.GetDegree() == 2
            and any(
                len(ring) == 5 and atom.GetIdx() in ring
                for ring in rings.AtomRings()
            )
        ):
            output.append(atom.GetIdx())
    return output


def _reverse_atom_mutation(
    target_smiles: str,
    edit_class: EditClass,
) -> list[dict[str, Any]]:
    molecule = Chem.MolFromSmiles(target_smiles)
    if molecule is None:
        return []
    target_canonical = Chem.MolToSmiles(molecule, canonical=True)
    candidates = []
    for target_index in _eligible_atoms(molecule, edit_class):
        parent_canonical = _mutate_element(
            target_canonical,
            target_index,
            edit_class.parent_element,
        )
        if parent_canonical is None or parent_canonical == target_canonical:
            continue
        parent_molecule = Chem.MolFromSmiles(parent_canonical)
        if (
            parent_molecule is None
            or len(Chem.GetMolFrags(parent_molecule)) != 1
        ):
            continue
        parent_indexes = []
        for parent_atom in parent_molecule.GetAtoms():
            if parent_atom.GetSymbol() != edit_class.parent_element:
                continue
            recovered = _mutate_element(
                parent_canonical,
                parent_atom.GetIdx(),
                edit_class.target_element,
            )
            if recovered == target_canonical:
                parent_indexes.append(parent_atom.GetIdx())
        if not parent_indexes:
            continue
        candidates.append(
            {
                "parent_smiles": parent_canonical,
                "target_smiles": target_canonical,
                "parent_atom_index": min(parent_indexes),
                "edit_class": edit_class,
            }
        )
    return candidates


def _mutate_element(
    smiles: str,
    atom_index: int,
    element: str,
) -> str | None:
    molecule = Chem.MolFromSmiles(smiles)
    if molecule is None:
        return None
    try:
        mutable = Chem.RWMol(molecule)
        atomic_number = Chem.GetPeriodicTable().GetAtomicNumber(element)
        mutable.GetAtomWithIdx(atom_index).SetAtomicNum(atomic_number)
        output = mutable.GetMol()
        Chem.SanitizeMol(output)
        return Chem.MolToSmiles(output, canonical=True)
    except (RuntimeError, ValueError):
        return None


def _stable_key(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _build_catalog_payload(
    csv_path: Path,
    catalog: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    return {
        "schema_version": "molhands-public-opvdb-acceptor-catalog.v1",
        "created_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "source": {
            "name": "OPV-DB v2.0.0 binary_strict_performance",
            "doi": SOURCE_URL,
            "license": SOURCE_LICENSE,
            "raw_file_sha256": _file_sha256(csv_path),
            "aggregation": (
                "RDKit-canonicalized acceptor SMILES; maximum reported PCE "
                "across associated binary-device rows"
            ),
        },
        "unique_acceptors": len(catalog),
        "records": catalog,
    }


def build_public_downstream_suite(
    csv_path: Path,
    *,
    task_path: Path = DEFAULT_PUBLIC_TASK_PATH,
    lock_path: Path = DEFAULT_PUBLIC_LOCK_PATH,
    catalog_path: Path = DEFAULT_PUBLIC_CATALOG_PATH,
    count: int = 40,
    pool_per_quartile: int = 60,
) -> dict[str, Any]:
    catalog, pce_values = _load_opvdb_csv(csv_path)
    quartiles = _quartiles(pce_values)
    pool_by_quartile: dict[int, list[str]] = defaultdict(list)
    for target_smiles, record in catalog.items():
        pce = float(record["pce_max_percent"])
        quartile = _quartile_index(pce, quartiles)
        pool_by_quartile[quartile].append(target_smiles)
    target_pool: list[str] = []
    for quartile in sorted(pool_by_quartile):
        ordered = sorted(
            pool_by_quartile[quartile],
            key=lambda smiles: _stable_key(
                f"{quartile}|{smiles}"
            ),
        )
        target_pool.extend(ordered[:pool_per_quartile])

    buckets: dict[tuple[str, int], list[dict[str, Any]]] = defaultdict(list)
    for target_smiles in target_pool:
        record = catalog[target_smiles]
        pce = float(record["pce_max_percent"])
        quartile = _quartile_index(pce, quartiles)
        for edit_class in EDIT_CLASSES:
            for candidate in _reverse_atom_mutation(
                target_smiles,
                edit_class,
            ):
                candidate.update(
                    {
                        "pce_max_percent": pce,
                        "pce_quartile": quartile,
                        "source_record": record,
                    }
                )
                buckets[(edit_class.slug, quartile)].append(candidate)

    priority: list[dict[str, Any]] = []
    for key in sorted(buckets):
        buckets[key].sort(
            key=lambda item: _stable_key(
                item["target_smiles"]
                + "|"
                + item["parent_smiles"]
                + "|"
                + item["edit_class"].slug
            )
        )
    positions = {key: 0 for key in buckets}
    while any(positions[key] < len(buckets[key]) for key in buckets):
        progressed = False
        for key in sorted(buckets):
            position = positions[key]
            if position < len(buckets[key]):
                priority.append(buckets[key][position])
                positions[key] += 1
                progressed = True
        if not progressed:
            break

    selected = []
    used_targets: set[str] = set()
    used_parents: set[str] = set()
    for candidate in priority:
        if (
            candidate["target_smiles"] in used_targets
            or candidate["parent_smiles"] in used_parents
        ):
            continue
        selected.append(candidate)
        used_targets.add(candidate["target_smiles"])
        used_parents.add(candidate["parent_smiles"])
        if len(selected) >= count:
            break
    if len(selected) < count:
        raise ValueError(
            f"only {len(selected)} unique downstream tasks could be constructed"
        )

    tasks: list[Task] = []
    for candidate in selected:
        edit_class: EditClass = candidate["edit_class"]
        target = str(candidate["target_smiles"])
        parent = str(candidate["parent_smiles"])
        atom_index = int(candidate["parent_atom_index"])
        record = candidate["source_record"]
        record_id = _stable_key(target)[:16]
        task_id = (
            f"public-opvdb-{edit_class.slug}-{record_id}"
        )
        tasks.append(
            Task(
                task_id=task_id,
                family="atom_edit",
                difficulty="medium",
                split="test",
                instruction=(
                    f"Starting from the parent molecule, change atom index "
                    f"{atom_index} from {edit_class.parent_element} to "
                    f"{edit_class.target_element}. Keep every other atom, "
                    "bond, and stereocenter unchanged."
                ),
                parent_smiles=[parent],
                operation="mutate_atom",
                operation_arguments={
                    "atom_index": atom_index,
                    "new_element": edit_class.target_element,
                },
                oracle=OracleSpec(kind="exact", expected_smiles=[target]),
                tags=[
                    "public-source=opvdb-v2.0.0",
                    f"source-doi={SOURCE_URL}",
                    f"edit-class={edit_class.slug}",
                    f"pce-max-percent={candidate['pce_max_percent']:.4f}",
                    f"pce-quartile={candidate['pce_quartile']}",
                    f"record-id={record_id}",
                    f"association-count={record['association_count']}",
                    "downstream=exact-record-query",
                ],
                source="public-opvdb-v2.0.0-derived-v1",
            )
        )

    task_path.parent.mkdir(parents=True, exist_ok=True)
    task_path.write_text(
        "\n".join(
            json.dumps(task.model_dump(mode="json"), ensure_ascii=False, sort_keys=True)
            for task in tasks
        )
        + "\n",
        encoding="utf-8",
    )
    catalog_payload = _build_catalog_payload(csv_path, catalog)
    catalog_path.write_text(
        json.dumps(
            catalog_payload,
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )

    audit = {
        "schema_version": "molhands-public-downstream-suite.v1",
        "created_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "task_count": len(tasks),
        "task_set_sha256": task_set_sha256(tasks),
        "task_file_sha256": _file_sha256(task_path),
        "catalog_file_sha256": _file_sha256(catalog_path),
        "source_csv_sha256": catalog_payload["source"]["raw_file_sha256"],
        "source": catalog_payload["source"],
        "target_pool_size": len(target_pool),
        "target_pool_per_quartile": pool_per_quartile,
        "pce_quartile_cutoffs": quartiles,
        "edit_classes": dict(
            sorted(Counter(
                item["edit_class"].slug for item in selected
            ).items())
        ),
        "pce_quartiles": dict(
            sorted(Counter(
                str(item["pce_quartile"]) for item in selected
            ).items())
        ),
        "target_pce_range": [
            min(item["pce_max_percent"] for item in selected),
            max(item["pce_max_percent"] for item in selected),
        ],
        "parent_generation": (
            "Each parent is obtained by applying one inverse MolHands atom "
            "mutation to a target acceptor with a measured PCE record."
        ),
    }
    lock_path.write_text(
        json.dumps(audit, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return audit


def verify_public_downstream_suite(
    task_path: Path = DEFAULT_PUBLIC_TASK_PATH,
    *,
    lock_path: Path = DEFAULT_PUBLIC_LOCK_PATH,
    catalog_path: Path = DEFAULT_PUBLIC_CATALOG_PATH,
) -> dict[str, Any]:
    tasks = load_tasks(task_path)
    lock = json.loads(lock_path.read_text(encoding="utf-8"))
    if task_set_sha256(tasks) != lock["task_set_sha256"]:
        raise ValueError("public downstream task-set hash mismatch")
    if _file_sha256(catalog_path) != lock["catalog_file_sha256"]:
        raise ValueError("public downstream catalog hash mismatch")
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    for task in tasks:
        target = task.oracle.expected_smiles[0]
        if target not in catalog["records"]:
            raise ValueError(
                f"downstream target is absent from catalog: {task.task_id}"
            )
    return {
        "task_count": len(tasks),
        "task_set_sha256": lock["task_set_sha256"],
        "edit_classes": lock["edit_classes"],
        "pce_quartiles": lock["pce_quartiles"],
    }


def _tag_value(tags: list[str], key: str) -> str | None:
    prefix = f"{key}="
    for tag in tags:
        if tag.startswith(prefix):
            return tag[len(prefix) :]
    return None


def _downstream_outcome(
    task: Task,
    submission: Submission,
    catalog: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    target = task.oracle.expected_smiles[0]
    target_record = catalog["records"][target]
    target_pce = float(target_record["pce_max_percent"])
    if submission.outcome != "structure":
        return {
            "status": (
                "rejected"
                if submission.outcome == "rejected"
                else "failed"
            ),
            "target_pce_percent": target_pce,
            "delivered_structures": [],
            "wrong_records": [],
        }
    canonical = []
    for raw in submission.structures:
        report = validate_smiles(raw)
        if report.valid and report.canonical_smiles is not None:
            canonical.append(report.canonical_smiles)
    if not canonical:
        return {
            "status": "invalid_structure",
            "target_pce_percent": target_pce,
            "delivered_structures": [],
            "wrong_records": [],
        }
    if target in canonical:
        return {
            "status": "correct_record",
            "target_pce_percent": target_pce,
            "delivered_structures": canonical,
            "wrong_records": [],
        }
    wrong_records = []
    for smiles in canonical:
        record = catalog["records"].get(smiles)
        if record is None:
            continue
        returned_pce = float(record["pce_max_percent"])
        wrong_records.append(
            {
                "smiles": smiles,
                "pce_max_percent": returned_pce,
                "absolute_pce_error": abs(returned_pce - target_pce),
                "signed_pce_error": returned_pce - target_pce,
            }
        )
    return {
        "status": "wrong_record" if wrong_records else "no_record",
        "target_pce_percent": target_pce,
        "delivered_structures": canonical,
        "wrong_records": wrong_records,
    }


def _cluster_bootstrap_mean(
    grouped: dict[str, list[float]],
    *,
    iterations: int,
    rng: random.Random,
) -> tuple[float, float]:
    keys = sorted(grouped)
    if not keys:
        return 0.0, 0.0
    samples = []
    for _ in range(iterations):
        chosen = [keys[rng.randrange(len(keys))] for _ in keys]
        values = [value for key in chosen for value in grouped[key]]
        samples.append(fmean(values))
    samples.sort()
    return (
        samples[int(0.025 * (len(samples) - 1))],
        samples[int(0.975 * (len(samples) - 1))],
    )


def analyze_downstream_runs(
    run_payloads: list[dict[str, Any]],
    *,
    tasks: list[Task],
    catalog: dict[str, Any],
    bootstrap_iterations: int = 4000,
    bootstrap_seed: int = 20261218,
) -> dict[str, Any]:
    task_by_id = {task.task_id: task for task in tasks}
    parent_clusters = {
        task.task_id: task.parent_smiles[0] for task in tasks
    }
    records: list[dict[str, Any]] = []
    for payload in run_payloads:
        for raw in payload.get("runs", []):
            task = task_by_id.get(str(raw["task_id"]))
            if task is None:
                continue
            outcome = _downstream_outcome(
                task,
                Submission.model_validate(raw["submission"]),
                catalog,
            )
            records.append(
                {
                    "task_id": task.task_id,
                    "edit_class": _tag_value(task.tags, "edit-class"),
                    "task_parent": task.parent_smiles[0],
                    "task_target": task.oracle.expected_smiles[0],
                    "model": raw["model"],
                    "arm": raw["arm"],
                    "seed": int(raw["seed"]),
                    "exact_success": bool(
                        raw["evaluation"]["semantic_success"]
                    ),
                    **outcome,
                }
            )

    models = sorted({record["model"] for record in records})
    arms = list(
        dict.fromkeys(
            record["arm"]
            for record in sorted(
                records,
                key=lambda item: (
                    item["arm"] != "molhands",
                    item["arm"],
                ),
            )
        )
    )
    aggregates: dict[str, dict[str, Any]] = {}
    for model in models:
        aggregates[model] = {}
        for arm in arms:
            selected = [
                record
                for record in records
                if record["model"] == model and record["arm"] == arm
            ]
            if not selected:
                continue
            status = Counter(record["status"] for record in selected)
            wrong_records = [
                wrong
                for record in selected
                for wrong in record["wrong_records"]
            ]
            by_class: dict[str, Any] = {}
            for edit_class in sorted(
                {str(record["edit_class"]) for record in selected}
            ):
                class_records = [
                    record
                    for record in selected
                    if record["edit_class"] == edit_class
                ]
                class_status = Counter(
                    record["status"] for record in class_records
                )
                by_class[edit_class] = {
                    "evaluations": len(class_records),
                    "status": dict(class_status),
                    "correct_record_rate": (
                        class_status.get("correct_record", 0)
                        / len(class_records)
                    ),
                }
            aggregates[model][arm] = {
                "evaluations": len(selected),
                "status": dict(status),
                "exact_success": sum(
                    record["exact_success"] for record in selected
                ),
                "correct_record": status.get("correct_record", 0),
                "correct_record_rate": (
                    status.get("correct_record", 0) / len(selected)
                ),
                "wrong_record": status.get("wrong_record", 0),
                "wrong_record_rate": (
                    status.get("wrong_record", 0) / len(selected)
                ),
                "no_record": status.get("no_record", 0),
                "no_record_rate": (
                    status.get("no_record", 0) / len(selected)
                ),
                "rejected": status.get("rejected", 0),
                "failed": status.get("failed", 0),
                "invalid_structure": status.get("invalid_structure", 0),
                "wasted_queries": (
                    len(selected) - status.get("correct_record", 0)
                ),
                "wrong_record_large_error_count": sum(
                    float(item["absolute_pce_error"]) >= 5.0
                    for item in wrong_records
                ),
                "wrong_record_absolute_pce_error_mean": (
                    fmean(
                        float(item["absolute_pce_error"])
                        for item in wrong_records
                    )
                    if wrong_records
                    else None
                ),
                "by_edit_class": by_class,
            }

    rng = random.Random(bootstrap_seed)
    paired: dict[str, dict[str, Any]] = {}
    keyed = {
        (
            record["model"],
            record["task_id"],
            record["seed"],
            record["arm"],
        ): record
        for record in records
    }
    for model in models:
        paired[model] = {}
        for arm in arms:
            if arm == "molhands":
                continue
            differences: dict[str, list[float]] = defaultdict(list)
            discordant = Counter()
            joined = 0
            for task in tasks:
                seeds = {
                    record["seed"]
                    for record in records
                    if record["model"] == model
                    and record["task_id"] == task.task_id
                }
                for seed in sorted(seeds):
                    full = keyed.get((model, task.task_id, seed, "molhands"))
                    comparison = keyed.get((model, task.task_id, seed, arm))
                    if full is None or comparison is None:
                        continue
                    joined += 1
                    full_correct = full["status"] == "correct_record"
                    arm_correct = comparison["status"] == "correct_record"
                    differences[parent_clusters[task.task_id]].append(
                        float(full_correct) - float(arm_correct)
                    )
                    if full_correct and not arm_correct:
                        discordant[
                            f"molhands_correct_arm_{comparison['status']}"
                        ] += 1
                    elif arm_correct and not full_correct:
                        discordant[
                            f"arm_correct_molhands_{full['status']}"
                        ] += 1
            if not joined:
                continue
            low, high = _cluster_bootstrap_mean(
                differences,
                iterations=bootstrap_iterations,
                rng=rng,
            )
            paired[model][arm] = {
                "joined_evaluations": joined,
                "mean_correct_record_difference": fmean(
                    value
                    for values in differences.values()
                    for value in values
                ),
                "difference_ci95": [low, high],
                "discordant": dict(sorted(discordant.items())),
            }

    examples = [
        {
            "model": record["model"],
            "arm": record["arm"],
            "task_id": record["task_id"],
            "edit_class": record["edit_class"],
            "target_pce_percent": record["target_pce_percent"],
            "wrong_records": record["wrong_records"],
        }
        for record in records
        if record["status"] == "wrong_record"
    ]
    examples.sort(
        key=lambda item: (
            -max(
                float(wrong["absolute_pce_error"])
                for wrong in item["wrong_records"]
            ),
            item["task_id"],
            item["model"],
            item["arm"],
        )
    )
    return {
        "schema_version": "molhands-public-downstream-analysis.v1",
        "bootstrap_iterations": bootstrap_iterations,
        "bootstrap_seed": bootstrap_seed,
        "unit_of_inference": "parent-structure cluster",
        "models": models,
        "arms": arms,
        "task_count": len(tasks),
        "task_set_sha256": task_set_sha256(tasks),
        "caveat": (
            "correct_record is identical to exact edit success by construction. "
            "The additional information is the split of errors into wrong-record "
            "lookups, no-record outcomes, and non-structure submissions."
        ),
        "aggregates": aggregates,
        "paired_differences": paired,
        "wrong_record_examples": examples,
    }


def render_downstream_report(payload: dict[str, Any]) -> str:
    lines = [
        "# Public-data downstream consequence experiment",
        "",
        (
            f"Tasks: {payload['task_count']}. Data source: OPV-DB v2.0.0 "
            f"({SOURCE_URL}, {SOURCE_LICENSE})."
        ),
        "",
        (
            "The target molecule has a published PCE record. A valid but wrong "
            "submission either retrieves another molecule's record or retrieves "
            "no record. `correct_record` is algebraically coupled to exact edit "
            "success; the downstream consequence is the error split and the "
            "magnitude of wrong PCE values."
        ),
        "",
        "## Overall",
        "",
        (
            "| model | arm | exact | correct record | wrong record | no record | "
            "rejected/failed/invalid | wasted queries |"
        ),
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for model in payload["models"]:
        for arm in payload["arms"]:
            cell = payload["aggregates"][model].get(arm)
            if not cell:
                continue
            total = cell["evaluations"]
            label = DISPLAY_ARM_LABELS.get(arm, arm)
            lines.append(
                f"| `{model}` | {label} | {cell['exact_success']}/{total} | "
                f"{cell['correct_record']}/{total} "
                f"({cell['correct_record_rate']:.1%}) | "
                f"{cell['wrong_record']} ({cell['wrong_record_rate']:.1%}) | "
                f"{cell['no_record']} ({cell['no_record_rate']:.1%}) | "
                f"{cell['rejected'] + cell['failed'] + cell['invalid_structure']} | "
                f"{cell['wasted_queries']} |"
            )

    lines.extend(
        [
            "",
            "## Paired downstream consequences",
            "",
            (
                "Positive differences favor MolHands in retrieving the intended "
                "experimental record. Intervals resample parent structures."
            ),
            "",
            (
                "| model | comparison | joined | difference | 95% CI | "
                "discordant downstream outcomes |"
            ),
            "| --- | --- | ---: | ---: | ---: | --- |",
        ]
    )
    for model in payload["models"]:
        for arm, cell in payload["paired_differences"].get(model, {}).items():
            low, high = cell["difference_ci95"]
            label = DISPLAY_ARM_LABELS.get(arm, arm)
            discordant = ", ".join(
                f"{key}={value}"
                for key, value in cell["discordant"].items()
            ) or "none"
            lines.append(
                f"| `{model}` | {label} | {cell['joined_evaluations']} | "
                f"{cell['mean_correct_record_difference']:+.1%} | "
                f"{low:+.1%}--{high:+.1%} | {discordant} |"
            )

    lines.extend(
        [
            "",
            "## By edit class",
            "",
            (
                "| model | arm | edit class | evaluations | correct record | "
                "wrong record | no record |"
            ),
            "| --- | --- | --- | ---: | ---: | ---: | ---: |",
        ]
    )
    for model in payload["models"]:
        for arm in payload["arms"]:
            cell = payload["aggregates"][model].get(arm)
            if not cell:
                continue
            label = DISPLAY_ARM_LABELS.get(arm, arm)
            for edit_class, summary in cell["by_edit_class"].items():
                status = summary["status"]
                lines.append(
                    f"| `{model}` | {label} | `{edit_class}` | "
                    f"{summary['evaluations']} | "
                    f"{status.get('correct_record', 0)} | "
                    f"{status.get('wrong_record', 0)} | "
                    f"{status.get('no_record', 0)} |"
                )

    examples = payload.get("wrong_record_examples", [])
    lines.extend(
        [
            "",
            "## Wrong-record examples",
            "",
            (
                "| model | arm | task | target PCE | returned PCE | abs error |"
            ),
            "| --- | --- | --- | ---: | ---: | ---: |",
        ]
    )
    for example in examples[:20]:
        wrong = example["wrong_records"][0]
        lines.append(
            f"| `{example['model']}` | `{example['arm']}` | "
            f"`{example['task_id']}` | "
            f"{example['target_pce_percent']:.2f}% | "
            f"{wrong['pce_max_percent']:.2f}% | "
            f"{wrong['absolute_pce_error']:.2f} pp |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    build = subparsers.add_parser("build")
    build.add_argument("--csv", type=Path, required=True)
    build.add_argument("--tasks", type=Path, default=DEFAULT_PUBLIC_TASK_PATH)
    build.add_argument("--lock", type=Path, default=DEFAULT_PUBLIC_LOCK_PATH)
    build.add_argument("--catalog", type=Path, default=DEFAULT_PUBLIC_CATALOG_PATH)
    build.add_argument("--count", type=int, default=40)

    verify = subparsers.add_parser("verify")
    verify.add_argument("--tasks", type=Path, default=DEFAULT_PUBLIC_TASK_PATH)
    verify.add_argument("--lock", type=Path, default=DEFAULT_PUBLIC_LOCK_PATH)
    verify.add_argument("--catalog", type=Path, default=DEFAULT_PUBLIC_CATALOG_PATH)

    analyze = subparsers.add_parser("analyze")
    analyze.add_argument("--tasks", type=Path, default=DEFAULT_PUBLIC_TASK_PATH)
    analyze.add_argument("--catalog", type=Path, default=DEFAULT_PUBLIC_CATALOG_PATH)
    analyze.add_argument("--run", type=Path, action="append", required=True)
    analyze.add_argument("--output", type=Path, required=True)
    analyze.add_argument("--json-output", type=Path, required=True)
    analyze.add_argument("--bootstrap-iterations", type=int, default=4000)

    args = parser.parse_args()
    if args.command == "build":
        payload = build_public_downstream_suite(
            args.csv,
            task_path=args.tasks,
            lock_path=args.lock,
            catalog_path=args.catalog,
            count=args.count,
        )
    elif args.command == "verify":
        payload = verify_public_downstream_suite(
            args.tasks,
            lock_path=args.lock,
            catalog_path=args.catalog,
        )
    else:
        run_payloads = [
            json.loads(path.read_text(encoding="utf-8"))
            for path in args.run
        ]
        catalog = json.loads(
            args.catalog.read_text(encoding="utf-8")
        )
        payload = analyze_downstream_runs(
            run_payloads,
            tasks=load_tasks(args.tasks),
            catalog=catalog,
            bootstrap_iterations=args.bootstrap_iterations,
        )
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.json_output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            render_downstream_report(payload),
            encoding="utf-8",
        )
        args.json_output.write_text(
            json.dumps(
                payload,
                ensure_ascii=False,
                indent=2,
                sort_keys=True,
            )
            + "\n",
            encoding="utf-8",
        )
    print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
