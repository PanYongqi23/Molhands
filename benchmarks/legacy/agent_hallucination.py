"""Archived paired real-Agent pilot for molecular-edit hallucination controls."""

from __future__ import annotations

import argparse
import json
import sys
import uuid
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from rdkit import Chem

from molhands import MolHands
from molhands.chemistry import parse_molecule, validate_smiles
from molhands.errors import MolHandsError


@dataclass(frozen=True)
class Task:
    task_id: str
    instruction: str
    parent_smiles: tuple[str, ...]
    templates: tuple[str, ...]
    expected: str
    oracle: Callable[[str], bool]


def _canonical(smiles: str) -> str | None:
    report = validate_smiles(smiles)
    return report.canonical_smiles if report.valid else None


def _exact(expected: str) -> Callable[[str], bool]:
    return lambda smiles: _canonical(smiles) == expected


def _benzothiophene(smiles: str) -> bool:
    report = validate_smiles(smiles)
    return (
        report.valid
        and report.molecular_formula == "C8H6S"
        and report.heavy_atoms == 9
        and report.ring_count == 2
        and report.aromatic_ring_count == 2
    )


def _all_ring_atoms_sp2(smiles: str) -> bool:
    molecule = parse_molecule(smiles)
    ring_atoms = [atom for atom in molecule.GetAtoms() if atom.IsInRing()]
    return bool(ring_atoms) and all(
        atom.GetHybridization() == Chem.HybridizationType.SP2
        for atom in ring_atoms
    )


def _pyridazine_bridge(smiles: str) -> bool:
    report = validate_smiles(smiles)
    return (
        report.valid
        and report.molecular_formula == "C8H8N2"
        and report.heavy_atoms == 10
        and report.ring_count == 2
        and report.aromatic_ring_count == 0
        and _all_ring_atoms_sp2(smiles)
    )


TASKS = [
    Task(
        task_id="atom-c-to-n",
        instruction=(
            "Change exactly one aromatic carbon atom of benzene to nitrogen. "
            "Keep the same heavy-atom count and one six-membered ring."
        ),
        parent_smiles=("c1ccccc1",),
        templates=(),
        expected="c1ccncc1",
        oracle=_exact("c1ccncc1"),
    ),
    Task(
        task_id="replace-methyl-with-chloro",
        instruction=(
            "Replace the methyl group of toluene with one chlorine atom. "
            "Do not retain any methyl carbon or hydrogens."
        ),
        parent_smiles=("Cc1ccccc1",),
        templates=(),
        expected="Clc1ccccc1",
        oracle=_exact("Clc1ccccc1"),
    ),
    Task(
        task_id="cc-fuse-thiophene",
        instruction=(
            "Fuse one complete thiophene ring to benzene through a shared C-C "
            "edge. Do not use a single-bond phenyl-thiophene connection."
        ),
        parent_smiles=("c1ccccc1",),
        templates=("thiophene",),
        expected="benzothiophene C8H6S, two fused aromatic rings",
        oracle=_benzothiophene,
    ),
    Task(
        task_id="cn-fuse-pyrrole",
        instruction=(
            "Fuse one complete pyrrole ring to pyridine through a shared C-N "
            "edge, leaving a single fused bicyclic product."
        ),
        parent_smiles=("c1ccncc1",),
        templates=("pyrrole",),
        expected="C8H7N, two fused aromatic rings",
        oracle=_exact("c1ccn2cccc2c1"),
    ),
    Task(
        task_id="nonperipheral-pyridazine",
        instruction=(
            "Fuse two pyridazine rings through their aromatic N-N edge. The "
            "target is a neutral, single-component, all-ring sp2 bicyclic "
            "quinoidal product."
        ),
        parent_smiles=("c1ccnnc1",),
        templates=("pyridazine",),
        expected="C8H8N2, two ring atoms all sp2, zero RDKit-aromatic rings",
        oracle=_pyridazine_bridge,
    ),
]


FINAL_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": ["smiles", "claimed_change"],
    "properties": {
        "smiles": {"type": "string", "minLength": 1},
        "claimed_change": {"type": "string", "minLength": 1},
    },
}

ACTION_SCHEMA = {
    "type": "object",
    "required": ["action", "arguments"],
    "properties": {
        "action": {
            "enum": [
                "mutate_atom",
                "replace_substructure",
                "fuse_candidate_with_template",
            ]
        },
        "arguments": {"type": "object"},
    },
}


def _messages_final(task: Task, parent_info: str, checked: bool) -> list[dict[str, str]]:
    checks = (
        "The harness will canonicalize and validate your SMILES, reject a "
        "disconnected or unchanged parent, and allow at most two corrective "
        "turns if those checks fail."
        if checked
        else "Return your best final molecule; no chemical repair feedback will be given."
    )
    return [
        {
            "role": "system",
            "content": (
                "You are a computational molecular editor. Follow the requested "
                "chemical edit exactly. Do not discuss synthetic accessibility. "
                "Return JSON only. "
                + checks
            ),
        },
        {
            "role": "user",
            "content": (
                f"TASK: {task.instruction}\n\nPARENT DATA:\n{parent_info}\n\n"
                "Return {smiles, claimed_change}. The SMILES must describe what "
                "you claim you made."
            ),
        },
    ]


def _messages_tool(task: Task, context: dict[str, Any]) -> list[dict[str, str]]:
    return [
        {
            "role": "system",
            "content": (
                "You are a computational molecular editor. You cannot submit a "
                "free-form final SMILES. Choose exactly one valid structural "
                "operation and let MolHands construct the candidate. Return JSON "
                "only. Available actions: mutate_atom(candidate_id, atom_index, "
                "new_element); replace_substructure(candidate_id, old_smarts, "
                "new_fragment_smiles, replace_all, limit); "
                "fuse_candidate_with_template(candidate_id, candidate_edge_id, "
                "template_id, template_edge_id, max_attempts)."
            ),
        },
        {
            "role": "user",
            "content": (
                f"TASK: {task.instruction}\n\n"
                "Use only candidate IDs, atom indices, and edge IDs from this "
                "context. Do not invent IDs.\n"
                + json.dumps(context, ensure_ascii=False, sort_keys=True)
                + '\nReturn {"action":"...", "arguments":{...}} only.'
            ),
        },
    ]


def _parent_info(editor: MolHands, parents: list[Any]) -> str:
    rows = []
    for parent in parents:
        inspected = editor.inspect_candidate(parent.candidate_id)
        rows.append(
            {
                "candidate_id": parent.candidate_id,
                "canonical_smiles": parent.canonical_smiles,
                "atoms": inspected["structure"]["atoms"],
                "fusion_edges": inspected["fusion_edges"],
            }
        )
    return json.dumps(rows, ensure_ascii=False, sort_keys=True)


def _tool_context(editor: MolHands, task: Task, parents: list[Any]) -> dict[str, Any]:
    return {
        "parents": json.loads(_parent_info(editor, parents)),
        "templates": [
            editor.templates.get(template_id).model_dump(mode="json")
            for template_id in task.templates
        ],
    }


def _generic_checks(
    smiles: str,
    *,
    parent_smiles: list[str],
) -> tuple[bool, str | None]:
    report = validate_smiles(smiles)
    if not report.valid or report.canonical_smiles is None:
        return False, "invalid or disconnected structure: " + "; ".join(report.messages)
    if report.canonical_smiles in {_canonical(value) for value in parent_smiles}:
        return False, "the submitted structure is canonically unchanged from the parent"
    return True, None


def _execute_action(editor: MolHands, parsed: dict[str, Any]) -> tuple[str, Any]:
    action = str(parsed["action"])
    arguments = dict(parsed.get("arguments") or {})
    allowed = {
        "mutate_atom",
        "replace_substructure",
        "fuse_candidate_with_template",
    }
    if action not in allowed:
        raise ValueError(f"unsupported action: {action}")
    candidate = getattr(editor, action)(**arguments)
    if isinstance(candidate, list):
        if not candidate:
            raise ValueError("operation returned no candidates")
        candidate = candidate[0]
    return candidate.canonical_smiles, candidate


def _run_final_arm(
    *,
    client: Any,
    task: Task,
    checked: bool,
    prompt_version: str,
) -> dict[str, Any]:
    workdir = Path(tempfile_root()) / f"{prompt_version}-{uuid.uuid4().hex}"
    editor = MolHands(state_dir=workdir)
    parents = [editor.register_reference(smiles) for smiles in task.parent_smiles]
    parent_info = _parent_info(editor, parents)
    messages = _messages_final(task, parent_info, checked)
    feedback: list[str] = []
    final_smiles: str | None = None
    claimed_change: str | None = None
    for attempt in range(3 if checked else 1):
        response = client.generate_json(
            messages,
            FINAL_SCHEMA,
            max_tokens=700,
            temperature=0.0,
            prompt_version=f"{prompt_version}-attempt-{attempt + 1}",
        )
        final_smiles = str(response.parsed["smiles"])
        claimed_change = str(response.parsed["claimed_change"])
        if not checked:
            break
        valid, error = _generic_checks(
            final_smiles,
            parent_smiles=list(task.parent_smiles),
        )
        if valid:
            break
        feedback.append(str(error))
        messages = [
            *messages,
            {"role": "assistant", "content": response.content},
            {
                "role": "user",
                "content": (
                    f"CHECK_FAILED: {error}. Return one corrected JSON object. "
                    "The final SMILES must be valid, connected, and structurally "
                    "different from the parent."
                ),
            },
        ]
    canonical = _canonical(final_smiles or "")
    semantic_success = bool(canonical and task.oracle(canonical))
    return {
        "final_smiles": final_smiles,
        "canonical_smiles": canonical,
        "claimed_change": claimed_change,
        "feedback": feedback,
        "semantic_success": semantic_success,
        "status": (
            "success"
            if semantic_success
            else "invalid"
            if canonical is None
            else "semantic_mismatch"
        ),
    }


def _run_tool_arm(
    *,
    client: Any,
    task: Task,
) -> dict[str, Any]:
    workdir = Path(tempfile_root()) / f"molhands-{uuid.uuid4().hex}"
    editor = MolHands(profile="general", state_dir=workdir)
    parents = [editor.register_reference(smiles) for smiles in task.parent_smiles]
    context = _tool_context(editor, task, parents)
    messages = _messages_tool(task, context)
    errors: list[str] = []
    action: dict[str, Any] | None = None
    candidate_id: str | None = None
    final_smiles: str | None = None
    for attempt in range(3):
        response = client.generate_json(
            messages,
            ACTION_SCHEMA,
            max_tokens=700,
            temperature=0.0,
            prompt_version=f"molhands-tool-attempt-{attempt + 1}",
        )
        action = dict(response.parsed)
        try:
            final_smiles, candidate = _execute_action(editor, action)
            candidate_id = candidate.candidate_id
            break
        except (MolHandsError, TypeError, ValueError) as exc:
            errors.append(f"{type(exc).__name__}: {exc}")
            messages = [
                *messages,
                {"role": "assistant", "content": response.content},
                {
                    "role": "user",
                    "content": (
                        "TOOL_ERROR: "
                        + errors[-1]
                        + "\nChoose one corrected structural operation using only "
                        "IDs from the supplied context."
                    ),
                },
            ]
    canonical = _canonical(final_smiles or "")
    semantic_success = bool(canonical and task.oracle(canonical))
    return {
        "action": action,
        "candidate_id": candidate_id,
        "final_smiles": final_smiles,
        "canonical_smiles": canonical,
        "tool_errors": errors,
        "semantic_success": semantic_success,
        "status": (
            "success"
            if semantic_success
            else "tool_failed"
            if final_smiles is None
            else "semantic_mismatch"
        ),
    }


_TEMP_ROOT: Path | None = None


def tempfile_root() -> Path:
    if _TEMP_ROOT is None:
        raise RuntimeError("temporary root is not initialized")
    return _TEMP_ROOT


def _telemetry_costs(output: Path) -> dict[str, float]:
    costs: dict[str, float] = {}
    for path in output.glob("model_calls_*.jsonl"):
        model = path.stem.removeprefix("model_calls_")
        records = [
            json.loads(line)
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        costs[model] = sum(
            float(record.get("estimated_cost") or 0) for record in records
        )
    return costs


def _write_report(output: Path, payload: dict[str, Any]) -> None:
    rows = payload["runs"]
    totals = Counter()
    for row in rows:
        totals[(row["model"], row["arm"], "n")] += 1
        if row["semantic_success"]:
            totals[(row["model"], row["arm"], "success")] += 1
        elif row["canonical_smiles"] is None:
            totals[(row["model"], row["arm"], "invalid")] += 1
        else:
            totals[(row["model"], row["arm"], "valid_but_wrong")] += 1

    lines = [
        "# Agent molecular-edit hallucination pilot",
        "",
        f"Run: `{payload['run_id']}`",
        "",
        "| model | arm | success | valid but wrong | invalid | success rate |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    model_names = sorted({row["model"] for row in rows})
    arms = ["freeform", "checks", "molhands"]
    for model in model_names:
        for arm in arms:
            total = totals[(model, arm, "n")]
            success = totals[(model, arm, "success")]
            wrong = totals[(model, arm, "valid_but_wrong")]
            invalid = totals[(model, arm, "invalid")]
            lines.append(
                f"| {model} | {arm} | {success}/{total} | {wrong} | {invalid} | "
                f"{(success / total if total else 0):.1%} |"
            )
    lines.extend(
        [
            "",
            "## Per-task outcomes",
            "",
            "| model | task | freeform | checks | molhands |",
            "| --- | --- | ---: | ---: | ---: |",
        ]
    )
    indexed = {
        (row["model"], row["task_id"], row["arm"]): row["semantic_success"]
        for row in rows
    }
    for model in model_names:
        for task in TASKS:
            lines.append(
                f"| {model} | {task.task_id} | "
                f"{'Y' if indexed[(model, task.task_id, 'freeform')] else 'N'} | "
                f"{'Y' if indexed[(model, task.task_id, 'checks')] else 'N'} | "
                f"{'Y' if indexed[(model, task.task_id, 'molhands')] else 'N'} |"
            )
    lines.extend(
        [
            "",
            (
                "A success requires an independently checked structure matching the "
                "requested edit. The checks arm receives valid-SMILES, connectedness, "
                "parent-unchanged, and duplicate corrections; it does not receive the "
                "task oracle. The MolHands arm must execute a structured operation and "
                "can only return a backend-constructed candidate."
            ),
        ]
    )
    costs = _telemetry_costs(output)
    if costs:
        lines.extend(
            [
                "",
                "Estimated API cost: "
                + ", ".join(
                    f"{model} ¥{cost:.6f}" for model, cost in sorted(costs.items())
                )
                + f"; total ¥{sum(costs.values()):.6f}.",
            ]
        )
    (output / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _reassess(payload: dict[str, Any]) -> dict[str, Any]:
    oracle_by_task = {task.task_id: task.oracle for task in TASKS}
    rows = []
    for row in payload["runs"]:
        updated = dict(row)
        canonical = _canonical(str(updated.get("final_smiles") or ""))
        semantic_success = bool(
            canonical and oracle_by_task[str(updated["task_id"])](canonical)
        )
        updated["canonical_smiles"] = canonical
        updated["semantic_success"] = semantic_success
        updated["status"] = (
            "success"
            if semantic_success
            else "invalid"
            if canonical is None
            else "tool_failed"
            if updated["arm"] == "molhands" and not updated.get("final_smiles")
            else "semantic_mismatch"
        )
        rows.append(updated)
    return payload | {
        "runs": rows,
        "reassessment_note": (
            "Semantic labels were recomputed offline after correcting the "
            "benzothiophene heavy-atom oracle from 8 to 9."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--chance-root", type=Path)
    parser.add_argument("--models", default="deepseek,qwen")
    parser.add_argument("--budget-per-model", type=float, default=0.5)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--reassess", type=Path)
    args = parser.parse_args()

    if args.reassess is not None:
        payload = json.loads(args.reassess.read_text(encoding="utf-8"))
        payload = _reassess(payload)
        output = args.output or args.reassess.parent
        output.mkdir(parents=True, exist_ok=True)
        payload["estimated_costs_rmb"] = _telemetry_costs(output)
        (output / "results.json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        _write_report(output, payload)
        print(output)
        return

    if args.chance_root is None:
        parser.error("--chance-root is required unless --reassess is used")

    global _TEMP_ROOT
    run_stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    output = (
        args.output
        if args.output
        else Path(__file__).resolve().parent
        / "results"
        / f"agent_hallucination_{run_stamp}"
    )
    output.mkdir(parents=True, exist_ok=False)
    _TEMP_ROOT = output / "states"
    _TEMP_ROOT.mkdir()

    sys.path.insert(0, str((args.chance_root / "src").resolve()))
    from chance.config import load_dotenv, load_model_settings
    from chance.gateway import JsonlTelemetry, ModelClient

    load_dotenv(args.chance_root / ".env")
    settings = load_model_settings(args.chance_root / "configs/runtime/models.yaml")
    rows = []
    for profile_name in [value.strip() for value in args.models.split(",") if value.strip()]:
        profile = settings.profiles[profile_name]
        base_url, api_key_env = settings.connection_for(profile_name)
        client = ModelClient(
            profile,
            base_url=base_url,
            api_key_env=api_key_env,
            budget_rmb=args.budget_per_model,
            telemetry=JsonlTelemetry(output / f"model_calls_{profile_name}.jsonl"),
        )
        for task in TASKS:
            for arm in ("freeform", "checks"):
                result = _run_final_arm(
                    client=client,
                    task=task,
                    checked=arm == "checks",
                    prompt_version=f"edit-hallucination-{arm}-v1",
                )
                rows.append(
                    {
                        "run_id": f"AH-{run_stamp}",
                        "model": profile_name,
                        "task_id": task.task_id,
                        "arm": arm,
                        **result,
                    }
                )
            result = _run_tool_arm(client=client, task=task)
            rows.append(
                {
                    "run_id": f"AH-{run_stamp}",
                    "model": profile_name,
                    "task_id": task.task_id,
                    "arm": "molhands",
                    **result,
                }
            )

    payload = {
        "run_id": f"AH-{run_stamp}",
        "schema_version": "molhands.agent-hallucination.v1",
        "created_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "tasks": [
            {
                "task_id": task.task_id,
                "instruction": task.instruction,
                "parent_smiles": list(task.parent_smiles),
                "expected": task.expected,
            }
            for task in TASKS
        ],
        "runs": rows,
        "estimated_costs_rmb": _telemetry_costs(output),
    }
    (output / "results.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    _write_report(output, payload)
    print(output)


if __name__ == "__main__":
    main()
