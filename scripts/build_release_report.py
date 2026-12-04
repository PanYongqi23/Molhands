"""Build the illustrated Chinese MolHands developer-preview release report."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.generate_release_figures import (
    DEFAULT_RESULTS_ROOT,
    configure_matplotlib,
    figure_application_comparison,
    figure_case_studies,
    figure_interface,
    figure_model_matrix,
    load_model_runs,
)

VERSION = "0.3.0a1"
REPORT_DATE = "2026-12-04"
ASSET_DIR = ROOT / "reports" / "release_assets"
HERO = ROOT / "docs" / "assets" / "release" / "molhands-cover.png"
MARKDOWN_PATH = ROOT / "reports" / f"MolHands_v{VERSION}_release_report.md"
DOCX_PATH = ROOT / "reports" / f"MolHands_v{VERSION}_release_report.docx"
HTML_PATH = ROOT / "reports" / f"MolHands_v{VERSION}_release_report.html"
CSS_PATH = ROOT / "reports" / "release_report.css"

NAVY = "17365D"
TEAL = "096176"
GOLD = "F09B00"
PALE = "F4F7F5"
MUTED = "5E6870"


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


def _set_cell_text(cell, value: str, *, bold: bool = False, size: float = 8.5) -> None:
    cell.text = ""
    paragraph = cell.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = paragraph.add_run(value)
    run.bold = bold
    run.font.size = Pt(size)
    run.font.name = "Microsoft YaHei"
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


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


def _setup_document(document: Document) -> None:
    section = document.sections[0]
    section.top_margin = Cm(1.7)
    section.bottom_margin = Cm(1.7)
    section.left_margin = Cm(1.9)
    section.right_margin = Cm(1.9)
    normal = document.styles["Normal"]
    normal.font.name = "Microsoft YaHei"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    normal.font.size = Pt(10)
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.line_spacing = 1.18
    for name, size, color in (
        ("Title", 27, NAVY),
        ("Heading 1", 17, NAVY),
        ("Heading 2", 12.5, TEAL),
        ("Heading 3", 10.5, "3D4852"),
    ):
        style = document.styles[name]
        style.font.name = "Microsoft YaHei"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor.from_string(color)
        style.font.bold = True
    header = section.header.paragraphs[0]
    header.text = f"MolHands {VERSION} · Developer Preview · {REPORT_DATE}"
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for run in header.runs:
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor(110, 118, 126)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.add_run("MolHands · ")
    footer.add_run("第 ")
    _add_field(footer, "PAGE")
    footer.add_run(" 页")


def _cover(document: Document) -> None:
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.add_run().add_picture(str(HERO), width=Inches(6.85))
    caption = document.add_paragraph()
    caption.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = caption.add_run("封面为本地 Qwen-Image 生成的编辑概念图，不代表真实分子或实验结果。")
    run.italic = True
    run.font.size = Pt(7.5)
    run.font.color.rgb = RGBColor(120, 126, 132)

    title = document.add_paragraph(style="Title")
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    title.add_run("MolHands 开发者预览")
    subtitle = document.add_paragraph()
    subtitle.paragraph_format.space_before = Pt(4)
    run = subtitle.add_run("让 AI Agent 操作分子时，合法文本不再被当作完成证据")
    run.font.size = Pt(14)
    run.font.color.rgb = RGBColor.from_string(TEAL)
    run.bold = True

    body = document.add_paragraph()
    body.paragraph_format.space_before = Pt(10)
    for text, bold in (
        ("MolHands ", True),
        (
            (
                "是 Agent 与化学后端之间的可靠操作层。模型选择类型化操作，"
                "后端构造并验证结构；每个候选都有稳定 ID、parent lineage、"
                "实际 graph diff 与 operation provenance。"
            ),
            False,
        ),
    ):
        run = body.add_run(text)
        run.bold = bold
        run.font.size = Pt(11)
    body.paragraph_format.line_spacing = 1.35

    meta = document.add_paragraph()
    _shade_paragraph(meta, PALE)
    meta.paragraph_format.space_before = Pt(12)
    meta.paragraph_format.space_after = Pt(8)
    run = meta.add_run(
        f"版本 {VERSION}  |  发布日期 {REPORT_DATE}  |  "
        "70 题统一矩阵  |  12 题应用集  |  MIT 开源核心"
    )
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor.from_string(MUTED)


def _heading(document: Document, text: str, level: int = 1) -> None:
    document.add_heading(text, level=level)


def _callout(document: Document, text: str) -> None:
    paragraph = document.add_paragraph()
    _shade_paragraph(paragraph, "F2F8F7")
    paragraph.paragraph_format.left_indent = Cm(0.18)
    paragraph.paragraph_format.right_indent = Cm(0.18)
    paragraph.paragraph_format.space_before = Pt(7)
    paragraph.paragraph_format.space_after = Pt(8)
    run = paragraph.add_run(text)
    run.font.color.rgb = RGBColor.from_string(NAVY)
    run.font.size = Pt(10)
    run.bold = True


def _table(
    document: Document,
    headers: list[str],
    rows: list[list[str]],
    widths: list[float] | None = None,
) -> None:
    table = document.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for index, header in enumerate(headers):
        cell = table.rows[0].cells[index]
        _shade(cell, NAVY)
        _set_cell_text(cell, header, bold=True)
        for run in cell.paragraphs[0].runs:
            run.font.color.rgb = RGBColor(255, 255, 255)
    for row in rows:
        cells = table.add_row().cells
        for index, value in enumerate(row):
            _set_cell_text(cells[index], value)
    if widths:
        for row in table.rows:
            for index, width in enumerate(widths):
                row.cells[index].width = Cm(width)
    document.add_paragraph()


def _image(document: Document, path: Path, caption: str, width: float = 6.75) -> None:
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.add_run().add_picture(str(path), width=Inches(width))
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run(caption)
    run.italic = True
    run.font.size = Pt(7.8)
    run.font.color.rgb = RGBColor(100, 108, 116)


def _add_page_break(document: Document) -> None:
    document.add_page_break()


def _report_body(document: Document) -> None:
    _add_page_break(document)
    _heading(document, "发布摘要")
    _callout(
        document,
        "第一版评价的关键并不是 MolHands 在所有任务上全面胜过普通 RDKit 工具；"
        "而是它把“模型猜一个 SMILES”变成了可检查、可追溯、可拒绝的结构操作。"
        "环融合与四配位手性是目前最稳定的差异点，普通局部编辑则与成熟 RDKit MCP 高度重叠。",
    )
    _table(
        document,
        ["问题", "MolHands 的处理"],
        [
            ["SMILES 非法", "后端拒绝并返回可操作错误，不写入候选库"],
            ["SMILES 合法但改错位置", "由类型化操作和独立 oracle 检查真实结构"],
            ["多步编辑忘记上一步结果", "后续步骤必须使用上一步返回的 candidate ID"],
            ["多个候选难追溯", "记录 parent lineage、canonical hash 和 operation provenance"],
            ["候选重复或重复提交", "按 canonical identity 去重，并以原子 batch 提交"],
        ],
        [3.4, 13.0],
    )
    _heading(document, "1. 设计原则", 2)
    for text in (
        "模型负责提出意图，化学后端负责真正构造结构。",
        "只有验证后的 candidate ID 才能进入后续操作。",
        "每次编辑都保留父结构、参数、backend、canonical hash 与实际 graph diff。",
        "结构合法不等于可合成；MolHands 不替代 DFT、性质预测或实验验证。",
    ):
        paragraph = document.add_paragraph(style="List Bullet")
        paragraph.add_run(text)

    _image(
        document,
        ASSET_DIR / "fig1_interface.png",
        "图 1  MolHands 的操作契约。模型只选择意图；候选、验证与来源由操作层生成。",
    )

    _heading(document, "2. 评测证据")
    document.add_paragraph(
        "统一矩阵把四个冻结隐藏集合并为 70 题，覆盖局部编辑、失败关闭、"
        "模板边环融合、四配位手性和两步/三步编辑。五个模型使用相同的五类提交接口；"
        "本页展示 seed 0 的类型化操作结果。"
    )
    _table(
        document,
        ["实验资产", "题量", "证据层级"],
        [
            ["真实功能分子本地编辑", "28", "3 模型 × 3 seed，主结果"],
            ["模板边环融合", "12", "3 模型 × 3 seed，主结果"],
            ["四配位手性", "15", "统一五模型矩阵"],
            ["两步/三步编辑", "15", "统一五模型矩阵"],
            ["P0–P2 应用场景", "12", "3 模型、三臂、单 seed"],
            ["统一覆盖矩阵", "70", "5 模型 × 5 实验臂，seed 0"],
        ],
        [5.5, 1.5, 9.0],
    )
    _image(
        document,
        ASSET_DIR / "fig2_model_matrix.png",
        "图 2  MolHands 在统一 70 题矩阵上的语义成功率。差异集中在多步任务；"
        "环融合与手性在五个模型上均完成全部任务。",
    )
    _callout(
        document,
        "读图边界：70 题矩阵是 seed 0；三 seed 重复并不构成独立样本。"
        "通用 RDKit MCP 在本地原子/键编辑中很强，因此不能把这张图解释为 MolHands 全面领先。",
    )

    _add_page_break(document)
    _heading(document, "3. 为什么普通合法性检查不够")
    document.add_paragraph(
        "RDKit 能判断一个 SMILES 是否可解析、价态是否合理，却不能判断它是否实现了"
        "用户要求的编辑。下面的结构全部来自冻结任务或真实模型轨迹。"
    )
    _image(
        document,
        ASSET_DIR / "fig3_case_studies.png",
        "图 3  局部编辑、环融合和手性的结构级对照。黄色为操作位点；"
        "红色文字标出真实出现过的错误结果。",
    )
    _heading(document, "环融合：差距最稳定的任务族", 2)
    document.add_paragraph(
        "12 个隐藏任务覆盖 C-C、C-N 和 N-N 融合边。MolHands 在三模型、三 seed "
        "共 108 次环融合评测中全部成功。自由 SMILES、合法性检查和通用 MCP "
        "即使提交完整结构，仍经常得到合法但拓扑或电荷状态错误的结果。"
    )
    _heading(document, "手性：字符串方向经常写反", 2)
    document.add_paragraph(
        "“设为 S 构型”不能靠检查 SMILES 是否合法来确认。MolHands 直接调用"
        " set_atom_stereocenter，再由后端重新计算 CIP，并在 inspection 与 graph diff "
        "中返回手性变化。五个模型在 15 题手性集上均完成 15/15。"
    )

    _add_page_break(document)
    _heading(document, "4. 三类应用场景")
    _table(
        document,
        ["场景", "输入", "MolHands 输出"],
        [
            [
                "P0 材料稠环",
                "已知芳香核 + 模板子集 + 环数/重原子约束",
                "合法、去重、带来源和 batch 的候选结构",
            ],
            [
                "P1 文献核对",
                "论文/专利中的文字编辑或结构声明",
                "精确 edit、真实 graph diff 或明确拒绝",
            ],
            [
                "P2 手性类似物",
                "指定 atom index 与 R/S 目标",
                "CIP 感知的候选及独立手性检查",
            ],
        ],
        [3.5, 6.1, 7.3],
    )
    _image(
        document,
        ASSET_DIR / "fig4_application_scenarios.png",
        "图 4  同题三臂应用对照。材料融合差距最大；强模型的普通文献核对可达到饱和；"
        "手性任务仍能区分字符串合法性与 CIP 正确性。",
    )
    _callout(
        document,
        "材料候选只证明结构构造、去重和 provenance。"
        "本报告不声称候选具有更好的 OLED/TADF 性能、结合活性或实验可合成性。",
    )

    _add_page_break(document)
    _heading(document, "5. 快速开始")
    code = document.add_paragraph()
    _shade_paragraph(code, "F2F2F2")
    code.paragraph_format.left_indent = Cm(0.25)
    run = code.add_run(
        "python -m venv .venv\n"
        r".\.venv\Scripts\python.exe -m pip install -e ." "\n"
        r".\.venv\Scripts\python.exe -m pip install -e "".[mcp]""" "\n"
        r".\.venv\Scripts\molhands.exe doctor"
    )
    run.font.name = "Consolas"
    run.font.size = Pt(8.5)
    document.add_paragraph(
        "MCP 是可选适配器；CReM 与 MOLCANO 也是可选 backend。"
        "RDKit-only 核心即可完成原子、键、子结构、R/S 与 candidate lineage 操作。"
    )
    document.add_paragraph(
        "在 Python 中，模型应传入由 inspect_candidate 返回的稳定 atom/bond ID；"
        "后续步骤使用 candidate_id，不复用另一套 SMILES 编号。"
    )

    _heading(document, "6. 限制与下一步")
    for text in (
        "普通本地编辑不构成相对成熟 RDKit MCP 的稳定优势。",
        "多步成功的上限仍受模型规划与错误恢复能力限制。",
        "CReM 片段操作尚未进入最终冻结矩阵；融合集也不是任意桥头拓扑的全集。",
        "双键 E/Z、轴向和螺旋手性尚未实现。",
        "MOLCANO 上游许可证元数据仍存在不一致，公开分发前需保持当前“不捆绑上游”的边界。",
        "下一步重点是 CReM 隐藏集、更多融合拓扑、独立 lineage/provenance 消融和外部安装反馈。",
    ):
        paragraph = document.add_paragraph(style="List Bullet")
        paragraph.add_run(text)

    _heading(document, "7. 复现")
    reproduce = document.add_paragraph()
    _shade_paragraph(reproduce, "F2F2F2")
    reproduce.paragraph_format.left_indent = Cm(0.25)
    run = reproduce.add_run(
        r".\.venv\Scripts\python.exe -m pytest" "\n"
        r".\.venv\Scripts\python.exe -m ruff check src tests benchmarks examples scripts" "\n"
        r".\.venv\Scripts\python.exe -m benchmarks.molhands_bench audit-coverage" "\n"
        r".\.venv\Scripts\python.exe -m benchmarks.molhands_bench.application_suite audit" "\n"
        r".\.venv\Scripts\python.exe scripts\generate_release_figures.py" "\n"
        r".\.venv\Scripts\python.exe scripts\build_release_report.py"
    )
    run.font.name = "Consolas"
    run.font.size = Pt(8)
    document.add_paragraph(
        "发布图全部由冻结 task JSON 与模型结果 JSON 生成；"
        "封面由本地 Qwen-Image-2.1 生成，并在 manifest 中记录 prompt、seed、模型和用途。"
    )


def _markdown() -> str:
    return rf"""# MolHands {VERSION} 开发者预览

## 让 AI Agent 操作分子时，合法文本不再被当作完成证据

![MolHands release cover](../docs/assets/release/molhands-cover.png)

*封面为本地 Qwen-Image 生成的编辑概念图，不代表真实分子或实验结果。*

MolHands 是 Agent 与化学后端之间的可靠操作层。模型选择类型化操作，后端构造并验证结构；每个候选都有稳定 ID、parent lineage、实际 graph diff 与 operation provenance。

> **一句话结论：** 第一版最重要的结果不是 MolHands 在所有任务上全面胜过普通 RDKit 工具，而是它把“模型猜一个 SMILES”变成了可检查、可追溯、可拒绝的结构操作。环融合和四配位手性是目前最稳定的差异点。

## 当前证据

| 实验资产 | 题量 | 证据层级 |
| --- | ---: | --- |
| 真实功能分子本地编辑 | 28 | 3 模型 × 3 seed |
| 模板边环融合 | 12 | 3 模型 × 3 seed |
| 四配位手性 | 15 | 统一五模型矩阵 |
| 两步/三步编辑 | 15 | 统一五模型矩阵 |
| P0–P2 应用场景 | 12 | 3 模型、三臂、单 seed |
| 统一覆盖矩阵 | 70 | 5 模型 × 5 实验臂，seed 0 |

![Interface](release_assets/fig1_interface.png)

*图 1 模型只选择意图；候选、验证与来源由操作层生成。*

![Model matrix](release_assets/fig2_model_matrix.png)

*图 2 MolHands 的统一 70 题矩阵结果。差异集中在多步任务。*

## 为什么普通合法性检查不够

![Case studies](release_assets/fig3_case_studies.png)

*图 3 局部编辑、环融合和手性的结构级对照。*

## 三类应用场景

![Application scenarios](release_assets/fig4_application_scenarios.png)

*图 4 同题三臂应用对照。*

材料候选只证明结构构造、去重和 provenance，不证明光电器件性能或实验可合成性。

## 限制

- 普通本地编辑不构成相对成熟 RDKit MCP 的稳定优势。
- 多步上限仍受模型规划能力限制。
- CReM 尚未进入最终冻结矩阵；环融合也不是任意桥头拓扑的全集。
- 双键 E/Z、轴向和螺旋手性尚未实现。
- MOLCANO 上游许可证元数据仍需在重新分发前处理。

## 复现

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check src tests benchmarks examples scripts
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench audit-coverage
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench.application_suite audit
.\.venv\Scripts\python.exe scripts\generate_release_figures.py
.\.venv\Scripts\python.exe scripts\build_release_report.py
```
"""


def main() -> int:
    configure_matplotlib()
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    runs = load_model_runs(DEFAULT_RESULTS_ROOT)
    figure_interface(ASSET_DIR / "fig1_interface.svg")
    figure_model_matrix(runs, ASSET_DIR / "fig2_model_matrix.svg")
    figure_case_studies(
        ROOT
        / "benchmarks"
        / "molhands_bench"
        / "data"
        / "test_coverage_tasks.jsonl",
        ASSET_DIR / "fig3_case_studies.svg",
    )
    figure_application_comparison(
        DEFAULT_RESULTS_ROOT
        / "application_comparison_20261203"
        / "application_results.json",
        ASSET_DIR / "fig4_application_scenarios.svg",
    )

    document = Document()
    _setup_document(document)
    _cover(document)
    _report_body(document)
    document.save(DOCX_PATH)
    MARKDOWN_PATH.write_text(_markdown(), encoding="utf-8")
    pandoc = shutil.which("pandoc")
    if pandoc:
        subprocess.run(
            [
                pandoc,
                str(MARKDOWN_PATH),
                "--standalone",
                "--embed-resources",
                f"--resource-path={os.pathsep.join((str(MARKDOWN_PATH.parent), str(ROOT)))}",
                "--css",
                str(CSS_PATH),
                "--metadata",
                f"title=MolHands {VERSION} 开发者预览",
                "-o",
                str(HTML_PATH),
            ],
            check=True,
        )
    else:
        print("Pandoc not found; skipped standalone HTML report.")
    print(DOCX_PATH)
    print(MARKDOWN_PATH)
    if HTML_PATH.exists():
        print(HTML_PATH)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
