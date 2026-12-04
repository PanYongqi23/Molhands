"""Build the Chinese experiment report with RDKit skeletal structures."""

from __future__ import annotations

import json
import shutil
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor
from PIL import Image
from rdkit import Chem
from rdkit.Chem import Draw

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from benchmarks.molhands_bench.tasks import load_tasks
from molhands.templates import FragmentTemplateRegistry

DATA_DIR = ROOT / "benchmarks" / "results" / "model_suites" / (
    "all_features_all_models_20261203"
)
OUTPUT_DIR = ROOT / "reports"
ASSET_DIR = OUTPUT_DIR / "agent_edit_report_20261203_assets"
MARKDOWN_PATH = OUTPUT_DIR / "MolHands实验报告_20261203.md"
DOCX_PATH = OUTPUT_DIR / "MolHands实验报告_20261203.docx"
TASK_PATH = ROOT / "benchmarks" / "molhands_bench" / "data" / "test_coverage_tasks.jsonl"
APPLICATION_RESULTS_PATH = (
    ROOT
    / "benchmarks"
    / "results"
    / "application_comparison_20261203"
    / "application_results.json"
)
APPLICATION_SHOWCASE_DIR = ROOT / "docs" / "assets" / "application_scenarios"

MODEL_PATHS = {
    "DeepSeek-V4.1-Flash": (
        DATA_DIR / "paratera" / "DeepSeek-V4_1-Flash" / "seed-0" / "results.json"
    ),
    "Qwen3.8-Flash": (
        DATA_DIR / "paratera" / "Qwen3_8-Flash" / "seed-0" / "results.json"
    ),
    "GLM-4-FlashX": DATA_DIR / "paratera" / "GLM-4-FlashX" / "seed-0" / "results.json",
    "GPT-5.5": DATA_DIR / "gpt" / "gpt-5_5" / "seed-0" / "results.json",
    "GPT-5.6-Luna": DATA_DIR / "gpt" / "gpt-5_6-luna" / "seed-0" / "results.json",
}

DISPLAY_MODEL_BY_ID = {
    "DeepSeek-V4.1-Flash": "DeepSeek-V4.1-Flash",
    "Qwen3.8-Flash": "Qwen3.8-Flash",
    "GLM-4-FlashX": "GLM-4-FlashX",
    "gpt-5.5": "GPT-5.5",
    "gpt-5.6-luna": "GPT-5.6-Luna",
}

ARM_LABELS = {
    "freeform": "自由写 SMILES",
    "checked": "合法性检查",
    "rdkit_code": "写并执行 RDKit 代码",
    "rdkit_mcp": "通用 RDKit MCP",
    "molhands": "MolHands 类型化操作",
}

FAMILY_LABELS = {
    "atom_edit": "原子编辑",
    "bond_edit": "键编辑",
    "substructure_replace": "子结构替换",
    "reject": "非法请求拒绝",
    "fused_ring": "模板边融合",
    "stereo_edit": "四配位手性",
    "multistep": "两步/三步编辑",
}

STATUS_LABELS = {
    "success": "成功",
    "valid_but_wrong": "合法但改错",
    "invalid": "非法/未成结构",
    "wrong_rejection": "该给结构却拒绝",
    "rejection_mismatch": "拒绝理由不符",
    "failed": "运行失败",
}

MOLHANDS_MODEL = "gpt-5.5"
STEREO_MODEL = "DeepSeek-V4.1-Flash"
MULTISTEP_FAILURE_MODEL = "GLM-4-FlashX"

LOCAL_TASK = "holdout-electrolyte-primary-atom-2"
FUSION_TASK = "ring-fusion-triazine124-imidazole-c-n"
STEREO_TASK = "stereo-assign-unassigned-s"
MULTISTEP_TASK = "multistep-benzene-two-nitrogens"
MULTISTEP_FAILURE_TASK = "multistep-chiral-r-invert-then-chlorinate"


@dataclass(frozen=True)
class Block:
    kind: str
    value: Any


def load_report_data() -> tuple[
    dict[str, dict[str, Any]],
    dict[str, dict[str, dict[str, dict[str, Any]]]],
]:
    tasks = {task.task_id: task for task in load_tasks(TASK_PATH)}
    runs: dict[str, dict[str, dict[str, dict[str, Any]]]] = {}
    for model, path in MODEL_PATHS.items():
        payload = json.loads(path.read_text(encoding="utf-8"))
        runs[model] = defaultdict(dict)
        for run in payload["runs"]:
            runs[model][run["task_id"]][run["arm"]] = run
    return tasks, runs


def load_application_results() -> dict[str, Any]:
    return json.loads(APPLICATION_RESULTS_PATH.read_text(encoding="utf-8"))


def _white_background(source: Path, destination: Path) -> None:
    image = Image.open(source).convert("RGBA")
    canvas = Image.new("RGBA", image.size, (255, 255, 255, 255))
    canvas.alpha_composite(image)
    canvas.convert("RGB").save(destination, quality=95)
    if source != destination:
        source.unlink()


def render_grid(
    entries: list[tuple[str, str, list[int] | None]],
    output: Path,
    *,
    columns: int,
    size: tuple[int, int] = (430, 330),
) -> Path:
    molecules = []
    legends = []
    highlights = []
    colors = []
    for smiles, legend, atom_indices in entries:
        molecule = Chem.MolFromSmiles(smiles)
        if molecule is None:
            raise ValueError(f"cannot render invalid SMILES: {smiles}")
        molecules.append(molecule)
        legends.append(legend)
        selected = atom_indices or []
        highlights.append(selected)
        colors.append({index: (0.95, 0.75, 0.30) for index in selected})
    image = Draw.MolsToGridImage(
        molecules,
        molsPerRow=columns,
        subImgSize=size,
        legends=legends,
        highlightAtomLists=highlights,
        highlightAtomColors=colors,
        useSVG=False,
    )
    temporary = output.with_suffix(".raw.png")
    image.save(temporary)
    _white_background(temporary, output)
    return output


def create_assets(tasks: dict[str, dict[str, Any]]) -> dict[str, Path]:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    templates = FragmentTemplateRegistry()
    template = templates.get("imidazole")
    local = tasks[LOCAL_TASK]
    fusion = tasks[FUSION_TASK]
    stereo = tasks[STEREO_TASK]
    multistep = tasks[MULTISTEP_TASK]
    paths = {
        "local": render_grid(
            [
                (local.parent_smiles[0], "Parent: diethyl carbonate", [2]),
                (local.oracle.expected_smiles[0], "Target: one O replaced by S", [5]),
            ],
            ASSET_DIR / "local_edit.png",
            columns=2,
        ),
        "fusion": render_grid(
            [
                (fusion.parent_smiles[0], "Parent: triazine edge 0-5", [0, 5]),
                (template.smiles, "Template: imidazole edge 1-2", [1, 2]),
                (
                    fusion.oracle.expected_smiles[0],
                    "MolHands result: fused product",
                    [],
                ),
                (
                    "c1c[n+]2cnncc2[nH]1",
                    "Example wrong result: charged heterocycle",
                    [],
                ),
            ],
            ASSET_DIR / "ring_fusion.png",
            columns=2,
        ),
        "stereo": render_grid(
            [
                (stereo.parent_smiles[0], "Parent: unassigned stereocenter", [1]),
                (stereo.oracle.expected_smiles[0], "Target: S configuration", [1]),
                (
                    "C[C@H](Cl)Br",
                    "Common model error: R configuration",
                    [1],
                ),
            ],
            ASSET_DIR / "stereo_edit.png",
            columns=3,
        ),
        "multistep": render_grid(
            [
                (multistep.parent_smiles[0], "Step 0: benzene", []),
                (multistep.steps[0].expected_smiles[0], "Step 1: pyridine", []),
                (multistep.oracle.expected_smiles[0], "Step 2: diazine", []),
            ],
            ASSET_DIR / "multistep.png",
            columns=3,
        ),
    }
    application_comparison = ASSET_DIR / "application_comparison.png"
    material_candidates = ASSET_DIR / "application_material_candidates.png"
    shutil.copy2(
        APPLICATION_SHOWCASE_DIR / "application_comparison.png",
        application_comparison,
    )
    shutil.copy2(
        APPLICATION_SHOWCASE_DIR / "p0_materials_candidates.png",
        material_candidates,
    )
    paths["application_comparison"] = application_comparison
    paths["application_materials"] = material_candidates
    return paths


def _status(run: dict[str, Any]) -> str:
    return STATUS_LABELS.get(run["evaluation"]["status"], run["evaluation"]["status"])


def _first_structure(run: dict[str, Any]) -> str:
    values = run["submission"].get("structures") or []
    return values[0] if values else "（无结构）"


def _short_json(value: Any, limit: int = 150) -> str:
    text = json.dumps(value, ensure_ascii=False, sort_keys=True)
    return text if len(text) <= limit else text[: limit - 1] + "…"


def _trace_summary(run: dict[str, Any]) -> str:
    traces = run.get("tool_traces") or []
    if not traces:
        submission = run["submission"]
        if submission["outcome"] == "rejected":
            return f"直接拒绝：{submission.get('message') or submission.get('error_type')}"
        return f"直接提交：{_first_structure(run)}"
    rows = []
    for trace in traces:
        status = {
            "candidate": "得到候选",
            "error": "工具报错",
            "rejected": "明确拒绝",
        }[trace["status"]]
        structure = ", ".join(trace.get("structures") or [])
        suffix = f" -> {structure}" if structure else ""
        if trace.get("message"):
            suffix = f" -> {trace['message']}"
        rows.append(
            f"{trace['step']}. {trace['action']} "
            f"{_short_json(trace.get('arguments') or {}, 100)} [{status}]{suffix}"
        )
    return "\n".join(rows)


def summarize(runs: dict[str, dict[str, dict[str, dict[str, Any]]]]) -> dict[str, Any]:
    all_runs = [
        run
        for model in runs.values()
        for task_runs in model.values()
        for run in task_runs.values()
    ]
    by_model_arm = Counter()
    totals = Counter()
    by_family_arm = Counter()
    family_totals = Counter()
    for run in all_runs:
        model_id = DISPLAY_MODEL_BY_ID[run["model"]]
        key = (model_id, run["arm"])
        by_model_arm[key] += int(run["evaluation"]["semantic_success"])
        totals[key] += 1
        family_key = (run["family"], run["arm"])
        by_family_arm[family_key] += int(run["evaluation"]["semantic_success"])
        family_totals[family_key] += 1
    return {
        "by_model_arm": by_model_arm,
        "totals": totals,
        "by_family_arm": by_family_arm,
        "family_totals": family_totals,
    }


def _add_field(paragraph, instruction: str) -> None:
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    run._r.append(begin)
    text = OxmlElement("w:instrText")
    text.set(qn("xml:space"), "preserve")
    text.text = instruction
    run._r.append(text)
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    run._r.append(separate)
    run._r.append(OxmlElement("w:t"))
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(end)


def _shade(cell, fill: str) -> None:
    properties = cell._tc.get_or_add_tcPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill)
    properties.append(shading)


def _shade_paragraph(paragraph, fill: str) -> None:
    properties = paragraph._p.get_or_add_pPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill)
    properties.append(shading)


def _set_cell_text(cell, text: str, *, bold: bool = False) -> None:
    cell.text = ""
    paragraph = cell.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = paragraph.add_run(str(text))
    run.bold = bold
    run.font.size = Pt(9)


def _set_chinese_font(run, name: str = "Microsoft YaHei") -> None:
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)


def _setup_document(document: Document) -> None:
    section = document.sections[0]
    section.top_margin = Cm(1.8)
    section.bottom_margin = Cm(1.8)
    section.left_margin = Cm(2.0)
    section.right_margin = Cm(2.0)
    normal = document.styles["Normal"]
    normal.font.name = "Microsoft YaHei"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    normal.font.size = Pt(10.5)
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.line_spacing = 1.18
    for name, size, color in (
        ("Title", 26, "17365D"),
        ("Heading 1", 17, "17365D"),
        ("Heading 2", 13, "2E75B6"),
        ("Heading 3", 11, "404040"),
    ):
        style = document.styles[name]
        style.font.name = "Microsoft YaHei"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor.from_string(color)
        style.font.bold = True

    header = section.header.paragraphs[0]
    header.text = "MolHands 分子编辑实验报告 · 2026-12-03"
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for run in header.runs:
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor(120, 120, 120)

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.add_run("第 ")
    _add_field(footer, "PAGE")
    footer.add_run(" 页")


def blocks_for_report(
    tasks: dict[str, dict[str, Any]],
    runs: dict[str, dict[str, dict[str, dict[str, Any]]]],
    summary: dict[str, Any],
    assets: dict[str, Path],
    application: dict[str, Any],
) -> list[Block]:
    blocks: list[Block] = [
        Block("title", "MolHands 分子编辑实验报告"),
        Block("subtitle", "模型如何操作分子，为什么会做错，以及差距来自哪里"),
        Block(
            "meta",
            "日期：2026-12-03  |  统一隐藏集：70 题  |  应用场景集：12 题  |  "
            "模型：5 个历史模型 + GPT-6 应用实验  |  任务臂评测：1,750 次 + 108 次",
        ),
        Block(
            "callout",
            "一句话结论：MolHands 把“模型猜一个 SMILES”改成“模型选择化学操作，"
            "后端真正构造并验证分子”。在环融合和手性任务上差距最大；但多步任务"
            "仍会受模型规划能力限制，类型化工具不能替代正确规划。",
        ),
        Block("heading1", "先看懂这份报告"),
        Block(
            "para",
            "本报告不是只列分数。每个重要题型都会展示：题目原文、模型看到的分子上下文、"
            "Agent 实际做了哪些动作、正确结果，以及真实出现过的错误结果。文中的结构图是"
            "根据实验中的 canonical SMILES 事后生成，用于帮助阅读；模型本身只看到文本和 ID。",
        ),
        Block(
            "para",
            "键线式读法：线段端点和折点是碳，双线是双键，N/O/S/Cl/Br 等杂原子直接标出；"
            "实楔形表示朝向观察者，虚楔形表示远离观察者。图中黄色高亮只是报告标注，"
            "表示本题要操作的位置。",
        ),
        Block("heading2", "五个实验臂分别是什么"),
        Block(
            "table",
            {
                "headers": ["实验臂", "它允许模型做什么", "主要风险"],
                "rows": [
                    [
                        "自由写 SMILES",
                        "直接生成最终分子字符串",
                        "字符串可能非法，也可能合法但改错位置",
                    ],
                    [
                        "合法性检查",
                        "生成 SMILES 后允许最多两轮合法性反馈",
                        "只能知道“能不能解析”，不知道是否真的是目标分子",
                    ],
                    [
                        "写并执行 RDKit 代码",
                        "生成短 Python 脚本，在受限子进程运行",
                        "需要模型同时解决化学和编程；索引、状态常出错",
                    ],
                    [
                        "通用 RDKit MCP",
                        "调用普通原子/键工具，也可提交模型自写完整 SMILES",
                        "没有 MolHands 的候选注册、稳定 lineage 和融合边语义",
                    ],
                    [
                        "MolHands",
                        "选择类型化操作；化学后端构造结构；返回 candidate ID",
                        "不会自动消除规划错误；选了错误操作仍会失败",
                    ],
                ],
                "widths": [1.3, 3.1, 3.0],
            },
        ),
        Block("heading2", "怎样判断一次回答成功"),
        Block(
            "table",
            {
                "headers": ["结果", "含义"],
                "rows": [
                    ["成功", "最终结构与隐藏 oracle 一致，或正确拒绝了非法任务"],
                    ["合法但改错", "SMILES 能解析，但不是题目要求的分子"],
                    ["非法/未成结构", "无法解析、价态错误、多组分或没有给出结构"],
                    ["错误拒绝/拒绝理由不符", "该做时拒绝，或拒绝错误类型不满足题目要求"],
                    ["运行失败", "模型调用、工具调用或执行超时等未完成评测"],
                ],
                "widths": [1.5, 5.9],
            },
        ),
        Block("pagebreak", None),
        Block("heading1", "实验全景：我们到底测了哪些东西"),
        Block(
            "table",
            {
                "headers": ["实验资产", "题量", "目的", "是否进入最终统一矩阵"],
                "rows": [
                    [
                        "开发集",
                        "58",
                        "检查任务生成器、oracle 和负对照是否工作；用于开发调试",
                        "否",
                    ],
                    [
                        "真实分子本地编辑隐藏集",
                        "28",
                        "原子、键、子结构和安全拒绝；来自真实功能分子",
                        "是",
                    ],
                    [
                        "环融合隐藏集",
                        "12",
                        "C-C、C-N、N-N 模板边融合",
                        "是",
                    ],
                    [
                        "四配位手性隐藏集",
                        "15",
                        "设置 R/S、翻转、清除，以及非法手性请求",
                        "是",
                    ],
                    [
                        "多步编辑隐藏集",
                        "15",
                        "两步或三步编辑，必须把上一步 candidate ID 传给下一步",
                        "是",
                    ],
                    [
                        "接口校准集",
                        "28",
                        "验证参数说明和错误反馈是否能帮助模型纠正",
                        "否，作为诊断",
                    ],
                    [
                        "P0–P2 应用场景集",
                        "12",
                        "材料稠环、结构核对、手性类似物的三臂应用对照",
                        "否，独立展示与补充实验",
                    ],
                    [
                        "统一矩阵",
                        "70",
                        "四个隐藏集合并，5 个历史模型 × 5 个实验臂",
                        "报告主口径",
                    ],
                ],
                "widths": [1.7, 0.8, 3.7, 1.2],
            },
        ),
        Block(
            "para",
            "开发集不是“排行榜”。它用于确认题目本身可执行；真正用于对外解释的是冻结的"
            "本地编辑、环融合、手性和多步隐藏集。所有任务都有固定哈希，目标结构不会进入"
            "模型提示词。",
        ),
        Block("heading2", "基准自身的正负对照"),
        Block(
            "table",
            {
                "headers": ["基线", "结果", "这证明什么"],
                "rows": [
                    ["oracle", "70/70", "每道题记录的正确答案确实能被评分器接受"],
                    ["MolHands direct", "70/70", "每个操作和每段多步轨迹本身可执行"],
                    ["原样返回父结构", "0/70", "没有改动不能被误判为成功"],
                    ["打乱后的其他答案", "0/70", "其他题的正确答案不会误命中"],
                    ["非法结构", "0/70", "坏结构不会被接受"],
                ],
                "widths": [1.7, 1.0, 4.7],
            },
        ),
        Block("pagebreak", None),
        Block("heading1", "总成绩：统一矩阵"),
        Block(
            "para",
            "下表的每一格都是同一批 70 题。它是 seed 0 的统一跨模型矩阵；此前 DeepSeek、"
            "Qwen、GLM 在本地编辑和环融合上的三 seed 结果仍保留在各自报告中。",
        ),
    ]

    arm_order = ["freeform", "checked", "rdkit_code", "rdkit_mcp", "molhands"]
    model_order = list(MODEL_PATHS)
    arm_rows = []
    for model in model_order:
        row = [model]
        for arm in arm_order:
            success = summary["by_model_arm"][(model, arm)]
            total = summary["totals"][(model, arm)]
            row.append(f"{success}/{total}")
        arm_rows.append(row)
    blocks.append(
        Block(
            "table",
            {
                "headers": ["模型", *[ARM_LABELS[arm] for arm in arm_order]],
                "rows": arm_rows,
                "widths": [1.65, 1.02, 1.02, 1.05, 1.10, 1.10],
            },
        )
    )
    blocks.extend(
        [
            Block("heading2", "MolHands 分功能结果"),
            Block(
                "table",
                {
                    "headers": [
                        "模型",
                        "原子",
                        "键",
                        "替换",
                        "拒绝",
                        "融合",
                        "手性",
                        "多步",
                        "总计",
                    ],
                    "rows": [
                        [
                            model,
                            "7/7",
                            "7/7",
                            "7/7",
                            "7/7",
                            "12/12",
                            "15/15",
                            (
                                "5/15"
                                if model == "GLM-4-FlashX"
                                else "12/15"
                                if model == "GPT-5.6-Luna"
                                else "14/15"
                                if model == "GPT-5.5"
                                else "15/15"
                            ),
                            (
                                "60/70"
                                if model == "GLM-4-FlashX"
                                else "67/70"
                                if model == "GPT-5.6-Luna"
                                else "69/70"
                                if model == "GPT-5.5"
                                else "70/70"
                            ),
                        ]
                        for model in model_order
                    ],
                    "widths": [1.55, 0.55, 0.55, 0.65, 0.65, 0.65, 0.65, 0.65, 0.8],
                },
            ),
            Block("heading2", "所有模型合计后，每种任务的最好实验臂"),
        ]
    )
    pooled_rows = []
    for family, family_label in FAMILY_LABELS.items():
        total = summary["family_totals"][(family, "molhands")]
        values = {
            arm: summary["by_family_arm"][(family, arm)] for arm in arm_order
        }
        best_other = max(
            (arm for arm in arm_order if arm != "molhands"),
            key=lambda arm: values[arm],
        )
        pooled_rows.append(
            [
                family_label,
                f"{values['molhands']}/{total}",
                f"{ARM_LABELS[best_other]} {values[best_other]}/{total}",
            ]
        )
    blocks.extend(
        [
            Block(
                "table",
                {
                    "headers": ["任务族", "MolHands", "最强非 MolHands 臂"],
                    "rows": pooled_rows,
                    "widths": [2.2, 1.5, 3.7],
                },
            ),
            Block(
                "callout",
                "最重要的读法：本地原子、键和子结构编辑并不是 MolHands 的独占优势，"
                "通用 RDKit MCP 在这里非常强。真正稳定拉开差距的是环融合和手性；"
                "多步编辑有优势，但 GLM 只完成 5/15，说明工具不能替模型完成规划。",
            ),
            Block("pagebreak", None),
            Block("heading1", "应用场景补充：P0–P2 三臂对照"),
            Block(
                "para",
                "除了统一 70 题矩阵，我们另建了 12 题应用场景集，每题保留原有母体、操作和 "
                "oracle，只增加应用语境。三臂分别是裸模型直接写 SMILES、通用 RDKit MCP，"
                "以及 MolHands 类型化操作。P0 是材料稠环候选，P1 是论文/专利结构核对，"
                "P2 是手性类似物安全编辑。",
            ),
            Block(
                "image",
                (
                    assets["application_comparison"],
                    "图 1：同题三臂应用对照。四个面板依次为全部题目、P0、P1、P2。",
                ),
            ),
        ]
    )
    application_rows = []
    model_order = [
        "GLM-4-FlashX",
        "Qwen3.8-Flash",
        "gpt-6-astra",
    ]
    arm_labels = {
        "freeform": "裸模型",
        "rdkit_mcp": "通用 RDKit MCP",
        "molhands": "MolHands",
    }
    for model in model_order:
        row = [model.replace("gpt-6-astra", "GPT-6-Astra")]
        for arm in ("freeform", "rdkit_mcp", "molhands"):
            selected = next(
                item
                for item in application["rows"]
                if item["model"] == model
                and item["scenario"] == "all"
                and item["arm"] == arm
            )
            row.append(f"{selected['success']}/{selected['total']}")
        application_rows.append(row)
    p0_rows = []
    for model in model_order:
        row = [model.replace("gpt-6-astra", "GPT-6-Astra")]
        for arm in ("freeform", "rdkit_mcp", "molhands"):
            selected = next(
                item
                for item in application["rows"]
                if item["model"] == model
                and item["scenario"] == "p0_materials"
                and item["arm"] == arm
            )
            row.append(f"{selected['success']}/{selected['total']}")
        p0_rows.append(row)
    blocks.extend(
        [
            Block("heading2", "12 题总体结果"),
            Block(
                "table",
                {
                    "headers": [
                        "模型",
                        arm_labels["freeform"],
                        arm_labels["rdkit_mcp"],
                        arm_labels["molhands"],
                    ],
                    "rows": application_rows,
                    "widths": [1.7, 1.5, 2.0, 1.5],
                },
            ),
            Block(
                "callout",
                "三个模型的 MolHands 都是 12/12。最强对照 GPT-6-Astra 的裸模型与通用 "
                "RDKit MCP 都是 8/12；便宜模型上差距更大，但这一小样本仅用于应用验证。",
            ),
            Block("heading2", "P0：材料稠环候选扩展"),
            Block(
                "table",
                {
                    "headers": [
                        "模型",
                        arm_labels["freeform"],
                        arm_labels["rdkit_mcp"],
                        arm_labels["molhands"],
                    ],
                    "rows": p0_rows,
                    "widths": [1.7, 1.5, 2.0, 1.5],
                },
            ),
            Block(
                "image",
                (
                    assets["application_materials"],
                    "图 2：从 carbazole 出发生成的 12 个合法、去重、带 provenance 的芳香稠环候选。",
                ),
            ),
            Block(
                "para",
                "P0 是最稳定的应用差异：GLM 和 Qwen 的裸模型、通用 MCP 都是 0/4，"
                "GPT-6 的两个非 MolHands 臂都是 1/4；三个模型的 MolHands 都是 4/4。"
                "候选结构合法不等于具有更好的 OLED/TADF 性能，也不等于可合成。",
            ),
            Block("heading2", "P1 与 P2：哪些场景不应夸大"),
            Block(
                "para",
                "P1 普通局部结构核对在强模型上接近饱和：GPT-6 三个臂都是 4/4，"
                "Qwen 的通用 RDKit MCP 也是 4/4。这里 MolHands 的价值是 candidate ID、"
                "真实 diff、provenance 和原子 batch，而不是声称每一次局部编辑都优于普通工具。",
            ),
            Block(
                "para",
                "P2 手性场景中，MolHands 为 12/12；GPT-6 的裸模型与通用 RDKit MCP "
                "都是 3/4，Qwen 的通用 MCP 为 2/4。样本只有四个题，应作为方向性证据。",
            ),
            Block(
                "callout",
                "GPT-6-Astra 使用 Responses 协议、low reasoning、seed 0 和单次采样，"
                "因此应用场景结果是公开演示与冒烟研究，不替代多 seed 统计排名。",
            ),
            Block("pagebreak", None),
            Block("heading1", "案例一：精确局部编辑"),
            Block(
                "para",
                f"任务 ID：{LOCAL_TASK}。下面的动作表使用 GPT-5.5 的真实运行记录。",
            ),
            Block(
                "para",
                "题目是碳酸二乙酯（diethyl carbonate）。要求把 atom index 2 的氧改成硫，"
                "其他原子和连接关系不变。这个题不大，适合看清“改一个原子”到底意味着什么。",
            ),
            Block(
                "prompt",
                tasks[LOCAL_TASK].instruction,
            ),
            Block("image", (assets["local"], "图 3：左侧是父结构，黄色标出目标 O；右侧是正确产物。")),
            Block(
                "para",
                "MolHands 收到的不是“请写一个新 SMILES”，而是 candidate ID、原子索引和新元素。"
                "它调用 mutate_atom(candidate_id, atom_index=2, new_element='S')，化学后端在原图"
                "上替换原子，RDKit 再验证价态，最后返回新的 candidate ID。",
            ),
        ]
    )
    local_rows = []
    for arm in arm_order:
        run = runs["GPT-5.5"][LOCAL_TASK][arm]
        local_rows.append(
            [
                ARM_LABELS[arm],
                _status(run),
                _trace_summary(run),
            ]
        )
    blocks.extend(
        [
            Block(
                "table",
                {
                    "headers": ["GPT-5.5 实验臂", "判定", "真实动作/产物"],
                    "rows": local_rows,
                    "widths": [1.5, 1.0, 4.8],
                },
            ),
            Block(
                "para",
                "这道题五个臂在 GPT-5.5 上都成功，说明任务本身没有陷阱。局部编辑也不是"
                "MolHands 的“必赢区”：五个模型合计，原子编辑 MolHands 35/35，通用 MCP 也是"
                "35/35；键编辑是 35/35 对 34/35。MolHands 的价值更多来自工作流和复杂组合，"
                "而不是把每一次 C→N 操作神奇地变简单。",
            ),
            Block("pagebreak", None),
            Block("heading1", "案例二：模板边环融合，差距最明显"),
            Block(
                "para",
                f"任务 ID：{FUSION_TASK}。下面的动作表使用 GPT-5.5 的真实运行记录。",
            ),
            Block(
                "para",
                "题目要给 1,2,4-三嗪的 edge_0_5 和 imidazole 的 edge_1_2 做 C-N 共享边融合。"
                "“融合”不是把两个环用一根新单键连起来，而是让指定的一对环原子成为两个环共享的边。",
            ),
            Block("prompt", tasks[FUSION_TASK].instruction),
            Block(
                "image",
                (
                    assets["fusion"],
                    ("图 4：上排为父结构和模板；下排左为 MolHands 正确结果，"
                    "右为真实出现的带电错误结构。黄色标出被选择的融合边。"),
                ),
            ),
            Block(
                "para",
                "MolHands 先列出模板，拿到候选边和图派生边 ID，然后调用"
                "fuse_candidate_with_template；模板编号和边编号不是模型手写的 SMILES 坐标。"
                "这正是本工具与普通 SMILES 生成差距最大的地方。",
            ),
        ]
    )
    fusion_rows = []
    for arm in arm_order:
        run = runs["GPT-5.5"][FUSION_TASK][arm]
        fusion_rows.append([ARM_LABELS[arm], _status(run), _trace_summary(run)])
    blocks.extend(
        [
            Block(
                "table",
                {
                    "headers": ["GPT-5.5 实验臂", "判定", "真实动作/产物"],
                    "rows": fusion_rows,
                    "widths": [1.5, 1.0, 4.8],
                },
            ),
            Block(
                "callout",
                "这个案例里：自由 SMILES和合法性检查明确拒绝，因为不知道模板边坐标；"
                "通用 MCP 两次写出非法 SMILES，第三次虽然合法，却生成了带电、带额外氢的错误环；"
                "RDKit 代码臂也只是生成一个完整 SMILES，没有真正执行“按两条边共享融合”。"
                "MolHands 一次类型化调用得到正确产物。",
            ),
            Block(
                "para",
                "公平性说明：这是工具能力差异的一部分。MolHands 可以查询模板库和边 ID；"
                "通用 SMILES/代码臂没有被提供模板结构，只能凭模型知识重建。报告展示的是"
                "“模型在真实工具环境中能否完成工作”，不是单纯考模型记忆一个 SMILES。",
            ),
            Block("heading2", "环融合的五模型汇总"),
        ]
    )
    # The all-model pooled row is intentionally separate from per-model rows.
    fusion_totals = [
        [
            "五个模型合计",
            *[
                (
                    f"{summary['by_family_arm'][('fused_ring', arm)]}/"
                    f"{summary['family_totals'][('fused_ring', arm)]}"
                )
                for arm in arm_order
            ],
        ]
    ]
    blocks.extend(
        [
            Block(
                "table",
                {
                    "headers": ["范围", *[ARM_LABELS[arm] for arm in arm_order]],
                    "rows": fusion_totals,
                    "widths": [1.6, 1.05, 1.05, 1.05, 1.10, 1.10],
                },
            ),
            Block(
                "para",
                "五模型合计为 60 次环融合评测。MolHands 60/60；最好的替代方案是 RDKit 代码"
                "16/60，通用 MCP 只有 6/60。之前“MolHands 与 MCP 打平”的结论只属于本地编辑题。",
            ),
            Block("pagebreak", None),
            Block("heading1", "案例三：把手性从“没指定”改成 S"),
            Block(
                "para",
                f"任务 ID：{STEREO_TASK}。下面的动作表使用 {STEREO_MODEL} 的真实运行记录。",
            ),
            Block(
                "para",
                "父结构 CC(Cl)Br 的中心碳有四个不同取代基，但 SMILES 没有写 R/S。题目要求"
                "用 atom index 1 把它设为 S。注意：这里的难点不是画出另一个字符串，"
                "而是要让 CIP 定义的 S 真正落到这个中心上。",
            ),
            Block("prompt", tasks[STEREO_TASK].instruction),
            Block(
                "image",
                (
                    assets["stereo"],
                    "图 5：左为未指定父结构；中为正确 S 构型；右为真实错误回答中的 R 构型。",
                ),
            ),
        ]
    )
    stereo_rows = []
    for arm in arm_order:
        run = runs[STEREO_MODEL][STEREO_TASK][arm]
        stereo_rows.append([ARM_LABELS[arm], _status(run), _trace_summary(run)])
    blocks.extend(
        [
            Block(
                "table",
                {
                    "headers": [
                        f"{STEREO_MODEL} 实验臂",
                        "判定",
                        "真实动作/产物",
                    ],
                    "rows": stereo_rows,
                    "widths": [1.5, 1.0, 4.8],
                },
            ),
            Block(
                "para",
                "这里最能说明“合法不等于正确”：自由 SMILES 和普通合法性检查都返回"
                "C[C@H](Cl)Br，并声称它是 S；但它实际解析成 R。字符串本身合法，所以普通"
                "合法性反馈完全抓不到错误。MolHands 直接调用 set_atom_stereocenter(..., "
                "configuration='S')，后端根据邻居顺序设置标签并重新计算 CIP。",
            ),
            Block(
                "callout",
                "五模型手性总计：MolHands 75/75；自由 SMILES 36/75，checked 38/75，"
                "RDKit 代码 37/75，通用 MCP 39/75。MolHands 在每个模型上都是 15/15。",
            ),
            Block("pagebreak", None),
            Block("heading1", "案例四：两步编辑，差距来自状态管理"),
            Block(
                "para",
                f"任务 ID：{MULTISTEP_TASK}。下面的动作表使用 GPT-5.5 的真实运行记录。",
            ),
            Block(
                "para",
                "题目要求从苯开始，先把 atom index 0 的碳改成 N，再把新候选的 atom index 0 "
                "改成 N。最终应得到含两个氮的六元芳环，也就是二嗪。每一步都必须使用上一步"
                "返回的 candidate_id。",
            ),
            Block("prompt", tasks[MULTISTEP_TASK].instruction),
            Block(
                "image",
                (
                    assets["multistep"],
                    "图 6：苯经过第一步变成吡啶，第二步再得到一个氮，得到二嗪。",
                ),
            ),
            Block(
                "para",
                "MolHands 的 Agent 需要连续调用两次工具。第二步不是拿父结构重新开始，"
                "而是拿第一步返回的 candidate_id；每次成功后再刷新当前结构的原子索引。",
            ),
        ]
    )
    multi_rows = []
    for arm in arm_order:
        run = runs["GPT-5.5"][MULTISTEP_TASK][arm]
        multi_rows.append([ARM_LABELS[arm], _status(run), _trace_summary(run)])
    blocks.extend(
        [
            Block(
                "table",
                {
                    "headers": ["GPT-5.5 实验臂", "判定", "真实动作/产物"],
                    "rows": multi_rows,
                    "widths": [1.5, 1.0, 4.8],
                },
            ),
            Block(
                "para",
                "通用 MCP 只执行了第一步，返回吡啶；自由 SMILES/checked 也停在单氮结构。"
                "RDKit 代码虽然循环了两次，但每次都改旧结构里同一个 atom index 0，第二次"
                "没有产生新的氮。MolHands 之所以成功，是第二次明确使用上一步 candidate ID。",
            ),
            Block("heading2", "MolHands 也不是全能：GLM 的多步失败"),
            Block(
                "para",
                "在 multistep-chiral-r-invert-then-chlorinate 中，GLM 先用 MolHands 翻转 R→S，"
                "但第二步仍反复提交同一个 invert_atom_stereocenter 动作。工具正确拒绝了“"
                "翻转后没有新结构/重复候选”，模型却没有根据错误改为下一步的 F→Cl。"
                "这证明 MolHands 保证每一步可验证，但不能替模型选对下一步。",
            ),
            Block("pagebreak", None),
            Block("heading1", "到底哪些任务拉开了差距"),
            Block(
                "bullet",
                "环融合：最稳定的差距。五个模型的 MolHands 都是 12/12；通用 MCP 合计 6/60。",
            ),
            Block(
                "bullet",
                "手性：差距明确。MolHands 75/75；最好的基线是通用 MCP 39/75。"
                "尤其“合法性检查”无法识别 R/S 写反。",
            ),
            Block(
                "bullet",
                "多步：MolHands 合计 61/75，RDKit 代码 46/75，自由 SMILES 33/75。"
                "优势存在，但模型规划和错误恢复仍是瓶颈。",
            ),
            Block(
                "bullet",
                "本地原子/键/子结构编辑：通用 RDKit MCP 很强，MolHands 不应宣称全面领先。"
                "它的价值在稳定 candidate ID、来源记录、批量提交和复杂操作",
            ),
            Block(
                "bullet",
                "安全拒绝：MolHands 35/35；普通模型容易被要求“下一步必须改对”"
                "带偏，未能准确报告非法操作。",
            ),
            Block("heading2", "三个最重要的工程结论"),
            Block(
                "numbered",
                [
                    "结构合法性检查只能排除坏字符串，不能证明模型完成了想要的编辑。",
                    ("环融合和手性需要类型化操作；让模型自由写完整 SMILES 会明显增加"
                    "“合法但错误”。"),
                    "多步场景必须保存并传递 candidate ID；旧索引和旧结构是常见错误来源。",
                ],
            ),
            Block("pagebreak", None),
            Block("heading1", "所有模型的实验臂总表"),
            Block(
                "para",
                "以下数字来自统一矩阵，不是从旧报告拼接。每个模型的每个格子都是 70 题。",
            ),
        ]
    )
    blocks.append(
        Block(
            "table",
            {
                "headers": ["模型", *[ARM_LABELS[arm] for arm in arm_order]],
                "rows": arm_rows,
                "widths": [1.65, 1.02, 1.02, 1.05, 1.10, 1.10],
            },
        )
    )
    blocks.extend(
        [
            Block("heading1", "怎样复现"),
            Block(
                "code",
                ".venv\\Scripts\\python.exe -m benchmarks.molhands_bench audit-coverage\n"
                ".venv\\Scripts\\python.exe -m benchmarks.molhands_bench audit-stereo\n"
                ".venv\\Scripts\\python.exe -m benchmarks.molhands_bench audit-multistep\n"
                ".venv\\Scripts\\python.exe -m benchmarks.molhands_bench audit-fusion\n"
                ".venv\\Scripts\\python.exe -m benchmarks.molhands_bench.application_suite audit\n"
                ".venv\\Scripts\\python.exe examples\\applications\\run_scenario_showcase.py\n"
                ".venv\\Scripts\\python.exe -m pytest",
            ),
            Block(
                "para",
                "原始题目和 oracle 在 benchmarks/molhands_bench/data/ 下；完整模型输入、"
                "原始输出、工具轨迹和候选结构在 "
                "benchmarks/results/model_suites/all_features_all_models_20261203/ 下。",
            ),
            Block("heading1", "边界和限制"),
            Block(
                "bullet",
                "统一 70 题矩阵使用 seed 0；DeepSeek/Qwen/GLM 的旧本地编辑与环融合结果"
                "另有 seeds 0/1/2，需要分开阅读。",
            ),
            Block(
                "bullet",
                "70 题覆盖当前 benchmark 的全部任务族，但 CReM 片段操作和 fused-core search "
                "仍是独立开发/实验能力，不应从本矩阵推断它们的大规模隐藏集表现。",
            ),
            Block(
                "bullet",
                "结构合法不代表可合成；本报告不评价实验合成可行性、反应条件或性质优劣。",
            ),
            Block(
                "bullet",
                "环融合通用基线没有直接获得模板结构和边坐标，这是真实工具能力差异的一部分，"
                "报告已保留这一个解释边界。",
            ),
            Block(
                "bullet",
                "P0–P2 应用场景集是独立的小样本应用实验；GPT-6-Astra 只运行 seed 0、"
                "low reasoning，不应与 70 题五模型五臂矩阵混成一个排行榜。",
            ),
            Block(
                "bullet",
                "材料候选只证明结构构造、去重和 provenance，不证明 OLED/TADF 性能或实验"
                "可合成性；性质评价必须由固定外部模型或 DFT 完成。",
            ),
            Block(
                "bullet",
                "模型温度设为 0，但供应商实现不保证输出完全确定；单个失败案例用于解释机制，"
                "不用于单独估计成功率。",
            ),
            Block("heading1", "证据文件"),
            Block(
                "table",
                {
                    "headers": ["内容", "文件"],
                    "rows": [
                        ["统一题目", "benchmarks/molhands_bench/data/test_coverage_tasks.jsonl"],
                        ["统一结果目录", "benchmarks/results/model_suites/all_features_all_models_20261203"],
                        ["覆盖矩阵", "docs/COVERAGE_MATRIX.md"],
                        ["环融合报告", "docs/RING_FUSION_REPORT.md"],
                        ["手性报告", "docs/STEREO_REPORT.md"],
                        ["多步报告", "docs/MULTISTEP_REPORT.md"],
                        ["本地编辑报告", "docs/HOLDOUT_REPORT.md"],
                        ["GPT专项报告", "docs/GPT_HOLDOUT_REPORT.md"],
                        ["应用场景报告", "docs/APPLICATION_SCENARIOS.md"],
                        ["应用场景结果", "benchmarks/results/application_comparison_20261203"],
                        ["应用场景展示页", "docs/assets/application_scenarios/index.html"],
                    ],
                    "widths": [1.8, 5.5],
                },
            ),
        ]
    )
    return blocks


def render_markdown(blocks: list[Block], path: Path) -> None:
    lines = []
    for block in blocks:
        kind, value = block.kind, block.value
        if kind == "title":
            lines.extend([f"# {value}", ""])
        elif kind == "subtitle":
            lines.extend([f"## {value}", ""])
        elif kind == "meta":
            lines.extend([f"> {value}", ""])
        elif kind == "heading1":
            lines.extend([f"## {value}", ""])
        elif kind == "heading2":
            lines.extend([f"### {value}", ""])
        elif kind == "para":
            lines.extend([value, ""])
        elif kind == "callout":
            lines.extend([f"> **要点：** {value}", ""])
        elif kind == "prompt":
            lines.extend(["**考题原文**", "", f"> {value}", ""])
        elif kind == "bullet":
            lines.extend([f"- {value}", ""])
        elif kind == "numbered":
            lines.extend([f"{index}. {item}" for index, item in enumerate(value, 1)])
            lines.append("")
        elif kind == "code":
            lines.extend(["```powershell", value, "```", ""])
        elif kind == "table":
            headers = value["headers"]
            lines.append("| " + " | ".join(headers) + " |")
            lines.append("| " + " | ".join("---" for _ in headers) + " |")
            for row in value["rows"]:
                cells = [str(cell).replace("\n", "<br>") for cell in row]
                lines.append("| " + " | ".join(cells) + " |")
            lines.append("")
        elif kind == "image":
            image_path, caption = value
            relative = image_path.relative_to(path.parent).as_posix()
            lines.extend([f"![{caption}]({relative})", "", f"*{caption}*", ""])
        elif kind == "pagebreak":
            lines.extend(["---", ""])
    path.write_text("\n".join(lines), encoding="utf-8")


def render_docx(blocks: list[Block], path: Path) -> None:
    document = Document()
    _setup_document(document)
    document.core_properties.title = "MolHands 分子编辑实验报告"
    document.core_properties.subject = "LLM Agent 分子编辑、环融合、手性和多步实验"
    document.core_properties.author = "MolHands Project"
    for block in blocks:
        kind, value = block.kind, block.value
        if kind == "title":
            paragraph = document.add_paragraph(style="Title")
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.space_before = Pt(90)
            paragraph.add_run(value)
        elif kind == "subtitle":
            paragraph = document.add_paragraph()
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = paragraph.add_run(value)
            run.bold = True
            run.font.size = Pt(15)
            run.font.color.rgb = RGBColor(70, 70, 70)
        elif kind == "meta":
            paragraph = document.add_paragraph()
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = paragraph.add_run(value)
            run.font.size = Pt(9)
            run.font.color.rgb = RGBColor(100, 100, 100)
        elif kind == "heading1":
            document.add_heading(value, level=1)
        elif kind == "heading2":
            document.add_heading(value, level=2)
        elif kind == "para":
            paragraph = document.add_paragraph(value)
            paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        elif kind == "callout":
            table = document.add_table(rows=1, cols=1)
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            cell = table.cell(0, 0)
            _shade(cell, "EAF2F8")
            cell.text = ""
            paragraph = cell.paragraphs[0]
            run = paragraph.add_run("要点  ")
            run.bold = True
            run.font.color.rgb = RGBColor(31, 78, 121)
            paragraph.add_run(value)
        elif kind == "prompt":
            paragraph = document.add_paragraph()
            run = paragraph.add_run("考题原文")
            run.bold = True
            run.font.color.rgb = RGBColor(31, 78, 121)
            paragraph = document.add_paragraph()
            paragraph.style = document.styles["Quote"]
            paragraph.add_run(value)
        elif kind == "bullet":
            document.add_paragraph(value, style="List Bullet")
        elif kind == "numbered":
            for item in value:
                document.add_paragraph(item, style="List Number")
        elif kind == "code":
            paragraph = document.add_paragraph()
            paragraph.style = "No Spacing"
            _shade_paragraph(paragraph, "F2F2F2")
            run = paragraph.add_run(value)
            run.font.name = "Consolas"
            run.font.size = Pt(8)
        elif kind == "table":
            headers = value["headers"]
            rows = value["rows"]
            table = document.add_table(rows=1, cols=len(headers))
            table.style = "Table Grid"
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            for index, header in enumerate(headers):
                cell = table.rows[0].cells[index]
                _shade(cell, "1F4E79")
                cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                cell.text = ""
                run = cell.paragraphs[0].add_run(str(header))
                run.bold = True
                run.font.color.rgb = RGBColor(255, 255, 255)
                run.font.size = Pt(8)
            for row in rows:
                cells = table.add_row().cells
                for index, item in enumerate(row):
                    _set_cell_text(cells[index], str(item))
                    cells[index].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                    if sum(len(str(value).splitlines()) for value in row) > 8:
                        paragraph = cells[index].paragraphs[0]
                        for run in paragraph.runs:
                            run.font.size = Pt(8)
            document.add_paragraph()
        elif kind == "image":
            image_path, caption = value
            paragraph = document.add_paragraph()
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.add_run().add_picture(str(image_path), width=Inches(6.6))
            caption_paragraph = document.add_paragraph()
            caption_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = caption_paragraph.add_run(caption)
            run.italic = True
            run.font.size = Pt(8)
            run.font.color.rgb = RGBColor(100, 100, 100)
        elif kind == "pagebreak":
            document.add_page_break()
    path.parent.mkdir(parents=True, exist_ok=True)
    document.save(path)


def main() -> None:
    tasks, runs = load_report_data()
    application = load_application_results()
    assets = create_assets(tasks)
    summary = summarize(runs)
    blocks = blocks_for_report(tasks, runs, summary, assets, application)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    render_markdown(blocks, MARKDOWN_PATH)
    render_docx(blocks, DOCX_PATH)
    print(MARKDOWN_PATH)
    print(DOCX_PATH)
    print(ASSET_DIR)


if __name__ == "__main__":
    main()
