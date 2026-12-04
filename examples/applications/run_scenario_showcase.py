"""Generate the P0-P2 application showcase as JSON, SVG, and HTML."""

from __future__ import annotations

import argparse
import html
import json
import sys
import tempfile
from pathlib import Path
from typing import Any

from rdkit import Chem
from rdkit.Chem import Draw

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from benchmarks.molhands_bench.application_suite import (
    DEFAULT_APPLICATION_TASK_PATH,
    SCENARIO_SPECS,
)
from benchmarks.molhands_bench.models import Submission, Task
from benchmarks.molhands_bench.oracles import evaluate_submission
from benchmarks.molhands_bench.tasks import load_tasks
from molhands import MolHands
from molhands.errors import MolHandsError

CANDIDATE_OPERATIONS = {
    "mutate_atom",
    "change_bond",
    "replace_substructure",
    "fuse_candidate_with_template",
    "invert_atom_stereocenter",
    "set_atom_stereocenter",
    "clear_atom_stereocenter",
}


def _molecule(smiles: str):
    molecule = Chem.MolFromSmiles(smiles)
    if molecule is None:
        raise ValueError(f"cannot draw invalid SMILES: {smiles}")
    return molecule


def _svg_grid(
    path: Path,
    structures: list[str],
    legends: list[str],
    *,
    mols_per_row: int = 4,
) -> None:
    molecules = [_molecule(smiles) for smiles in structures]
    svg = Draw.MolsToGridImage(
        molecules,
        legends=legends,
        molsPerRow=mols_per_row,
        subImgSize=(420, 280),
        useSVG=True,
    )
    path.write_text(str(svg), encoding="utf-8")
    image = Draw.MolsToGridImage(
        molecules,
        legends=legends,
        molsPerRow=mols_per_row,
        subImgSize=(420, 280),
        useSVG=False,
    )
    image.save(path.with_suffix(".png"))


def _execute_task(task: Task) -> dict[str, Any]:
    with tempfile.TemporaryDirectory(
        prefix=f"molhands-showcase-{task.task_id}-"
    ) as workdir:
        editor = MolHands(
            profile="general",
            state_dir=Path(workdir),
            enforce_profile=False,
        )
        parent = editor.register_reference(
            task.parent_smiles[0],
            label=f"showcase:{task.task_id}",
        )
        arguments = dict(task.operation_arguments)
        if task.operation in CANDIDATE_OPERATIONS:
            arguments["candidate_id"] = parent.candidate_id
        try:
            result = getattr(editor, task.operation)(**arguments)
        except MolHandsError as exc:
            submission = Submission(
                outcome="rejected",
                error_type=type(exc).__name__,
                message=str(exc),
            )
            evaluation = evaluate_submission(
                task,
                submission,
                baseline="showcase:molhands-direct",
            )
            return {
                "task_id": task.task_id,
                "instruction": task.instruction,
                "parent_smiles": task.parent_smiles[0],
                "outcome": "rejected",
                "error_type": type(exc).__name__,
                "message": str(exc),
                "semantic_success": evaluation.semantic_success,
                "candidate_ids": [],
                "result_smiles": [],
            }
        candidates = result if isinstance(result, list) else [result]
        submission = Submission(
            outcome="structure",
            structures=[candidate.canonical_smiles for candidate in candidates],
        )
        evaluation = evaluate_submission(
            task,
            submission,
            baseline="showcase:molhands-direct",
        )
        first = candidates[0]
        return {
            "task_id": task.task_id,
            "instruction": task.instruction,
            "parent_smiles": task.parent_smiles[0],
            "outcome": "structure",
            "semantic_success": evaluation.semantic_success,
            "candidate_ids": [candidate.candidate_id for candidate in candidates],
            "result_smiles": [
                candidate.canonical_smiles for candidate in candidates
            ],
            "molecular_formula": first.molecular_formula,
            "ring_count": first.validation.ring_count,
            "aromatic_ring_count": first.validation.aromatic_ring_count,
            "operation": first.operation,
            "provenance": first.provenance,
        }


def _materials_candidates(output: Path) -> list[dict[str, Any]]:
    with tempfile.TemporaryDirectory(prefix="molhands-showcase-materials-") as workdir:
        editor = MolHands(
            profile="general",
            state_dir=Path(workdir),
            enforce_profile=False,
        )
        candidates = editor.search_fused_cores(
            seed_template_id="carbazole",
            template_ids=["pyridine", "imidazole", "thiazole"],
            min_rings=3,
            max_rings=4,
            max_results=12,
            beam_width=16,
            max_heavy_atoms=40,
            aromatic_only=True,
        )
        batch = editor.commit_batch(
            [candidate.candidate_id for candidate in candidates]
        )
    records = [
        {
            "candidate_id": candidate.candidate_id,
            "smiles": candidate.canonical_smiles,
            "molecular_formula": candidate.molecular_formula,
            "ring_count": candidate.validation.ring_count,
            "heavy_atoms": candidate.validation.heavy_atoms,
            "operation": candidate.operation,
            "backend": candidate.backend,
            "provenance": candidate.provenance,
        }
        for candidate in candidates
    ]
    _svg_grid(
        output / "p0_materials_candidates.svg",
        [record["smiles"] for record in records],
        [
            f"{record['molecular_formula']} · {record['ring_count']} rings"
            for record in records
        ],
    )
    (output / "p0_materials_candidates.json").write_text(
        json.dumps(
            {
                "seed": "carbazole",
                "templates": ["pyridine", "imidazole", "thiazole"],
                "candidate_count": len(records),
                "batch": batch.model_dump(),
                "candidates": records,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    return records


def _audit_records(tasks: list[Task], scenario: str) -> list[dict[str, Any]]:
    selected = [
        task
        for task in tasks
        if f"application:{scenario}" in task.tags
    ]
    return [_execute_task(task) for task in selected]


def _svg_before_after(
    path: Path,
    records: list[dict[str, Any]],
    *,
    scenario: str,
) -> None:
    structures: list[str] = []
    legends: list[str] = []
    for index, record in enumerate(records, start=1):
        structures.append(record["parent_smiles"])
        legends.append(f"{index} before")
        if record["result_smiles"]:
            structures.append(record["result_smiles"][0])
            legends.append(f"{index} MolHands result")
        else:
            structures.append(record["parent_smiles"])
            legends.append(f"{index} rejected")
    _svg_grid(
        path,
        structures,
        legends,
        mols_per_row=4 if scenario == "p2_chiral_analog" else 2,
    )


def _html_report(
    output: Path,
    *,
    materials: list[dict[str, Any]],
    p1_records: list[dict[str, Any]],
    p2_records: list[dict[str, Any]],
) -> None:
    def scenario_table(records: list[dict[str, Any]]) -> str:
        rows = []
        for record in records:
            result = (
                record["result_smiles"][0]
                if record.get("result_smiles")
                else f"{record.get('error_type')}: {record.get('message')}"
            )
            rows.append(
                "<tr>"
                f"<td><code>{html.escape(record['task_id'])}</code></td>"
                f"<td>{html.escape(record['instruction'])}</td>"
                f"<td><code>{html.escape(record['parent_smiles'])}</code></td>"
                f"<td><code>{html.escape(result)}</code></td>"
                f"<td>{'PASS' if record['semantic_success'] else 'FAIL'}</td>"
                "</tr>"
            )
        return (
            "<table><thead><tr><th>Task</th><th>Request</th><th>Before</th>"
            "<th>MolHands output</th><th>Check</th></tr></thead><tbody>"
            + "".join(rows)
            + "</tbody></table>"
        )

    material_rows = "".join(
        (
            "<tr>"
            f"<td>{index}</td>"
            f"<td><code>{html.escape(record['candidate_id'])}</code></td>"
            f"<td><code>{html.escape(record['smiles'])}</code></td>"
            f"<td>{html.escape(record['molecular_formula'])}</td>"
            f"<td>{record['ring_count']}</td>"
            f"<td>{record['heavy_atoms']}</td>"
            "</tr>"
        )
        for index, record in enumerate(materials, start=1)
    )
    document = f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>MolHands application showcase</title>
  <style>
    :root {{ color-scheme: light; --ink:#17202a; --muted:#59636e;
             --line:#d9dee3; --panel:#f6f8fa; --accent:#116b5b; }}
    body {{ margin:0; font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif;
            color:var(--ink); background:white; }}
    main {{ max-width:1180px; margin:auto; padding:42px 24px 64px; }}
    h1 {{ font-size:2.25rem; line-height:1.12; margin:0 0 12px; }}
    h2 {{ margin-top:48px; border-top:1px solid var(--line); padding-top:28px; }}
    h3 {{ margin-top:30px; }}
    .lede {{ font-size:1.16rem; color:var(--muted); max-width:850px; }}
    .callout {{ background:var(--panel); border-left:4px solid var(--accent);
                padding:16px 20px; margin:24px 0; }}
    img {{ width:100%; border:1px solid var(--line); background:white; }}
    table {{ width:100%; border-collapse:collapse; margin:18px 0 30px;
             font-size:.88rem; }}
    th,td {{ border:1px solid var(--line); padding:9px 10px;
             text-align:left; vertical-align:top; }}
    th {{ background:var(--panel); }}
    code {{ overflow-wrap:anywhere; font-size:.86em; }}
    .note {{ color:var(--muted); font-size:.92rem; }}
  </style>
</head>
<body><main>
  <h1>MolHands application scenarios</h1>
  <p class="lede">同一个 Agent 编辑请求，分别考察裸模型的 SMILES、通用
  RDKit MCP 和 MolHands typed operations。应用页展示 MolHands 的
  可执行结果；量化对照由 12 题配对 benchmark 提供。</p>
  <div class="callout"><strong>边界：</strong>材料候选只代表结构构造，
  不代表 OLED/TADF 性能或实验可合成性。性质筛选应交给外部 predictor 或 DFT。</div>

  <h2>P0 · 材料稠环候选扩展</h2>
  <p>从 carbazole 出发，以 pyridine、imidazole、thiazole 为扩展模板，
  在 3–4 环、重原子数上限和芳香性约束下生成并提交候选。</p>
  <img src="p0_materials_candidates.svg" alt="Fused-ring candidate gallery">
  <table><thead><tr><th>#</th><th>candidate ID</th><th>SMILES</th>
  <th>Formula</th><th>Rings</th><th>Heavy atoms</th></tr></thead>
  <tbody>{material_rows}</tbody></table>

  <h2>P1 · 论文/专利结构核对</h2>
  <p>文字描述必须落到目标结构、编辑位置或明确拒绝，而不是一个
  “能够解析但改错了”的 SMILES。</p>
  <img src="p1_literature_audit.svg" alt="Literature audit structures">
  {scenario_table(p1_records)}

  <h2>P2 · 手性类似物安全编辑</h2>
  <p>合法性检查不能证明 R/S 正确。MolHands 直接执行手性操作并返回
  可检查的候选，非法请求失败关闭。</p>
  <img src="p2_chiral_analog.svg" alt="Chiral analog structures">
  {scenario_table(p2_records)}

  <p class="note">本页由 <code>examples/applications/run_scenario_showcase.py</code>
  生成。所有图由 MolHands 公共 API 的输出结构渲染。</p>
</main></body></html>
"""
    (output / "index.html").write_text(document, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--tasks",
        type=Path,
        default=DEFAULT_APPLICATION_TASK_PATH,
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=PROJECT_ROOT / "docs" / "assets" / "application_scenarios",
    )
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)

    tasks = load_tasks(args.tasks)
    materials = _materials_candidates(args.output)
    p1_records = _audit_records(tasks, "p1_literature_audit")
    p2_records = _audit_records(tasks, "p2_chiral_analog")
    _svg_before_after(
        args.output / "p1_literature_audit.svg",
        p1_records,
        scenario="p1_literature_audit",
    )
    _svg_before_after(
        args.output / "p2_chiral_analog.svg",
        p2_records,
        scenario="p2_chiral_analog",
    )
    _html_report(
        args.output,
        materials=materials,
        p1_records=p1_records,
        p2_records=p2_records,
    )
    payload = {
        "scenarios": {
            scenario: SCENARIO_SPECS[scenario]["label"] for scenario in SCENARIO_SPECS
        },
        "materials": {
            "candidate_count": len(materials),
            "candidates": materials,
        },
        "p1_literature_audit": p1_records,
        "p2_chiral_analog": p2_records,
    }
    (args.output / "showcase_results.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(json.dumps({"output": str(args.output)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
