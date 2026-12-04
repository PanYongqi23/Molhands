"""Generate publication-oriented MolHands release figures from frozen results.

The script deliberately separates visual roles:

* Figure 1 is a code-native interface schematic.
* Figure 2 is a quantitative model-by-task-family matrix.
* Figure 3 renders real structures from the frozen task definitions with RDKit.
* Figure 4 is the paired application-scenario comparison.

Generated artwork must not be used for quantitative or chemical claims.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from PIL import Image
from rdkit import Chem
from rdkit.Chem import Draw

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from benchmarks.molhands_bench.tasks import load_tasks

DEFAULT_RESULTS_ROOT = ROOT / "benchmarks" / "results"
DEFAULT_OUTPUT = ROOT / "reports" / "release_assets"

MODEL_PATHS = {
    "DeepSeek-V4.1-Flash": (
        "model_suites/all_features_all_models_20261203/paratera/"
        "DeepSeek-V4_1-Flash/seed-0/results.json"
    ),
    "Qwen3.8-Flash": (
        "model_suites/all_features_all_models_20261203/paratera/"
        "Qwen3_8-Flash/seed-0/results.json"
    ),
    "GLM-4-FlashX": (
        "model_suites/all_features_all_models_20261203/paratera/"
        "GLM-4-FlashX/seed-0/results.json"
    ),
    "GPT-5.5": (
        "model_suites/all_features_all_models_20261203/gpt/"
        "gpt-5_5/seed-0/results.json"
    ),
    "GPT-5.6-Luna": (
        "model_suites/all_features_all_models_20261203/gpt/"
        "gpt-5_6-luna/seed-0/results.json"
    ),
}

FAMILY_ORDER = [
    "atom_edit",
    "bond_edit",
    "substructure_replace",
    "reject",
    "fused_ring",
    "stereo_edit",
    "multistep",
]
FAMILY_LABELS = {
    "atom_edit": "Atom",
    "bond_edit": "Bond",
    "substructure_replace": "Replace",
    "reject": "Reject",
    "fused_ring": "Fusion",
    "stereo_edit": "Stereo",
    "multistep": "Multi-step",
}
MODEL_LABELS = {
    "DeepSeek-V4.1-Flash": "DeepSeek\nV4.1 Flash",
    "Qwen3.8-Flash": "Qwen\n3.8 Flash",
    "GLM-4-FlashX": "GLM-4\nFlashX",
    "GPT-5.5": "GPT-5.5",
    "GPT-5.6-Luna": "GPT-5.6\nLuna",
}
ARM_ORDER = ["freeform", "rdkit_mcp", "molhands"]
ARM_LABELS = {
    "freeform": "Free-form SMILES",
    "rdkit_mcp": "Generic RDKit MCP",
    "molhands": "MolHands",
}
ARM_COLORS = {
    "freeform": "#808080",
    "rdkit_mcp": "#F09B00",
    "molhands": "#096176",
}
TEAL_DARK = "#096176"
TEAL_LIGHT = "#AFD2B7"
SAND = "#E6D9A5"
GOLD = "#F09B00"
RED = "#AE2012"
INK = "#1D2730"
MUTED = "#5E6870"
PALE = "#F6F7F4"


def configure_matplotlib() -> None:
    """Use deterministic publication defaults with a CJK fallback stack."""
    font_candidates = [
        Path(r"C:\Windows\Fonts\msyh.ttc"),
        Path(r"C:\Windows\Fonts\simhei.ttf"),
        Path(r"C:\Windows\Fonts\arial.ttf"),
    ]
    available = [str(path) for path in font_candidates if path.exists()]
    families = []
    if available:
        families.append(matplotlib.font_manager.FontProperties(fname=available[0]).get_name())
    families.extend(["DejaVu Sans", "sans-serif"])
    plt.rcParams.update(
        {
            "font.family": families,
            "font.size": 9,
            "axes.titlesize": 11,
            "axes.labelsize": 9,
            "xtick.labelsize": 8,
            "ytick.labelsize": 8,
            "legend.fontsize": 8,
            "axes.linewidth": 0.6,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "xtick.major.width": 0.6,
            "ytick.major.width": 0.6,
            "svg.fonttype": "none",
            "pdf.fonttype": 42,
            "savefig.facecolor": "white",
            "figure.facecolor": "white",
        }
    )


def save_figure(figure: plt.Figure, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    stem = output.with_suffix("")
    figure.savefig(stem.with_suffix(".png"), dpi=300, bbox_inches="tight")
    figure.savefig(stem.with_suffix(".svg"), bbox_inches="tight")
    figure.savefig(stem.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(figure)


def _box(
    axis: plt.Axes,
    x: float,
    y: float,
    width: float,
    height: float,
    title: str,
    body: str,
    *,
    face: str,
    edge: str,
) -> None:
    patch = FancyBboxPatch(
        (x, y),
        width,
        height,
        boxstyle="round,pad=0.014,rounding_size=0.018",
        linewidth=1.0,
        edgecolor=edge,
        facecolor=face,
        transform=axis.transAxes,
    )
    axis.add_patch(patch)
    axis.text(
        x + width / 2,
        y + height * 0.68,
        title,
        ha="center",
        va="center",
        fontsize=10.2,
        weight="bold",
        color=INK,
        transform=axis.transAxes,
    )
    axis.text(
        x + width / 2,
        y + height * 0.31,
        body,
        ha="center",
        va="center",
        fontsize=8.3,
        color=MUTED,
        linespacing=1.35,
        transform=axis.transAxes,
    )


def _arrow(axis: plt.Axes, start: tuple[float, float], end: tuple[float, float]) -> None:
    axis.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=12,
            linewidth=1.2,
            color=TEAL_DARK,
            transform=axis.transAxes,
        )
    )


def figure_interface(output: Path) -> None:
    figure, axis = plt.subplots(figsize=(10, 4.8))
    axis.set_axis_off()
    figure.subplots_adjust(left=0.035, right=0.97, top=0.84, bottom=0.08)
    figure.text(
        0.035,
        0.95,
        "Verified structure operations instead of trusted SMILES text",
        ha="left",
        va="top",
        fontsize=16,
        weight="bold",
        color=INK,
    )
    figure.text(
        0.035,
        0.885,
        "The model chooses an intent; the chemistry backend constructs, validates and records the actual edit.",
        ha="left",
        va="top",
        fontsize=9.4,
        color=MUTED,
    )

    _box(
        axis,
        0.02,
        0.30,
        0.17,
        0.34,
        "Agent intent",
        "choose operation\nstable ID + typed arguments",
        face="#F2F3F1",
        edge="#A8AFB3",
    )
    _box(
        axis,
        0.225,
        0.30,
        0.18,
        0.34,
        "MolHands",
        "validate request\nresolve stable indices",
        face="#EEF6F5",
        edge=TEAL_DARK,
    )
    _box(
        axis,
        0.44,
        0.30,
        0.17,
        0.34,
        "Chemistry backend",
        "RDKit · CReM · MOLCANO\nconstruct the graph",
        face="#FBF4E2",
        edge=GOLD,
    )
    _box(
        axis,
        0.645,
        0.30,
        0.16,
        0.34,
        "Verified candidate",
        "canonical identity\nactual graph diff",
        face="#EEF6F5",
        edge=TEAL_DARK,
    )
    _box(
        axis,
        0.84,
        0.30,
        0.14,
        0.34,
        "Auditable result",
        "lineage\natomic batch",
        face="#F6F1EF",
        edge=RED,
    )
    for start, end in (
        ((0.19, 0.47), (0.225, 0.47)),
        ((0.405, 0.47), (0.44, 0.47)),
        ((0.61, 0.47), (0.645, 0.47)),
        ((0.805, 0.47), (0.84, 0.47)),
    ):
        _arrow(axis, start, end)

    axis.text(
        0.50,
        0.15,
        "Models may propose the next step; only verified candidate IDs can seed the following operation.",
        ha="center",
        va="center",
        fontsize=9.2,
        color=TEAL_DARK,
        bbox={
            "boxstyle": "round,pad=0.45,rounding_size=0.2",
            "facecolor": "#F5FAF8",
            "edgecolor": "#C7DDD7",
            "linewidth": 0.8,
        },
        transform=axis.transAxes,
    )
    save_figure(figure, output)


def load_model_runs(results_root: Path) -> dict[str, list[dict]]:
    payload: dict[str, list[dict]] = {}
    for model, relative in MODEL_PATHS.items():
        path = results_root / relative
        data = json.loads(path.read_text(encoding="utf-8"))
        payload[model] = data["runs"]
    return payload


def figure_model_matrix(runs: dict[str, list[dict]], output: Path) -> None:
    models = list(MODEL_PATHS)
    columns = FAMILY_ORDER + ["all"]
    scores = np.zeros((len(models), len(columns)), dtype=float)
    annotations: list[list[str]] = []
    counts_by_family: dict[str, int] = {}

    for row, model in enumerate(models):
        model_runs = [run for run in runs[model] if run["arm"] == "molhands"]
        annotations_row: list[str] = []
        family_totals = defaultdict(int)
        family_success = defaultdict(int)
        for run in model_runs:
            family = run["family"]
            family_totals[family] += 1
            family_success[family] += int(run["evaluation"]["semantic_success"])
        counts_by_family = dict(family_totals)
        for col, family in enumerate(FAMILY_ORDER):
            total = family_totals[family]
            success = family_success[family]
            scores[row, col] = success / total if total else np.nan
            annotations_row.append(f"{success}/{total}")
        total = sum(family_totals.values())
        success = sum(family_success.values())
        scores[row, -1] = success / total
        annotations_row.append(f"{success}/{total}")
        annotations.append(annotations_row)

    cmap = LinearSegmentedColormap.from_list(
        "molhands_release",
        ["#F7F3E9", SAND, TEAL_LIGHT, TEAL_DARK],
    )
    figure, axis = plt.subplots(figsize=(10, 4.7))
    figure.subplots_adjust(left=0.11, right=0.92, top=0.80, bottom=0.23)
    image = axis.imshow(scores, cmap=cmap, vmin=0.55, vmax=1.0, aspect="auto")
    axis.set_xticks(
        np.arange(len(columns)),
        [
            (
                f"{FAMILY_LABELS.get(family, 'Overall')}\n"
                f"n={counts_by_family.get(family, 70)}"
            )
            for family in columns
        ],
    )
    axis.set_yticks(np.arange(len(models)), [MODEL_LABELS[model] for model in models])
    figure.text(
        0.04,
        0.965,
        "MolHands semantic success across the frozen 70-task matrix",
        ha="left",
        va="top",
        fontsize=14,
        weight="bold",
        color=INK,
    )
    figure.text(
        0.04,
        0.905,
        "Seed 0 · five models · typed-operation arm",
        ha="left",
        va="top",
        fontsize=8.5,
        color=MUTED,
    )
    axis.set_xticks(np.arange(-0.5, len(columns), 1), minor=True)
    axis.set_yticks(np.arange(-0.5, len(models), 1), minor=True)
    axis.grid(which="minor", color="white", linewidth=2.0)
    axis.tick_params(which="minor", bottom=False, left=False)
    for spine in axis.spines.values():
        spine.set_visible(False)
    for row in range(len(models)):
        for col in range(len(columns)):
            axis.text(
                col,
                row,
                annotations[row][col],
                ha="center",
                va="center",
                fontsize=8.6,
                weight="bold",
                color="white" if scores[row, col] >= 0.87 else INK,
            )
    colorbar = figure.colorbar(image, ax=axis, fraction=0.025, pad=0.025)
    colorbar.set_label("Semantic success", color=MUTED)
    colorbar.ax.tick_params(labelsize=7.5, colors=MUTED)
    colorbar.outline.set_visible(False)
    figure.text(
        0.04,
        0.015,
        "Cells show successful tasks / total tasks. The matrix is seed 0 and is not a multi-seed ranking.",
        ha="left",
        va="bottom",
        fontsize=8.1,
        color=MUTED,
    )
    save_figure(figure, output)


def _molecule_image(
    smiles: str,
    *,
    highlight_atoms: tuple[int, ...] = (),
) -> Image.Image:
    molecule = Chem.MolFromSmiles(smiles)
    if molecule is None:
        raise ValueError(f"Invalid frozen SMILES: {smiles}")
    return Draw.MolToImage(
        molecule,
        size=(520, 310),
        highlightAtoms=list(highlight_atoms),
        highlightColor=(1.0, 0.67, 0.02),
        highlightBonds=[],
    ).convert("RGB")


def figure_case_studies(tasks_path: Path, output: Path) -> None:
    tasks = {task.task_id: task for task in load_tasks(tasks_path)}
    local = tasks["holdout-electrolyte-primary-atom-2"]
    fusion = tasks["ring-fusion-triazine124-imidazole-c-n"]
    stereo = tasks["stereo-assign-unassigned-s"]

    rows = [
        (
            "A",
            "Precise local edit",
            [
                (
                    local.parent_smiles[0],
                    "Parent",
                    (2,),
                ),
                (
                    local.oracle.expected_smiles[0],
                    "Verified target",
                    (5,),
                ),
            ],
        ),
        (
            "B",
            "Edge-aware ring fusion",
            [
                (fusion.parent_smiles[0], "Parent edge 0–5", (0, 5)),
                ("c1c[nH]cn1", "Imidazole edge 1–2", (1, 2)),
                (
                    fusion.oracle.expected_smiles[0],
                    "MolHands result",
                    (),
                ),
                (
                    "c1c[n+]2cnncc2[nH]1",
                    "Valid but wrong",
                    (),
                ),
            ],
        ),
        (
            "C",
            "Tetrahedral stereochemistry",
            [
                (stereo.parent_smiles[0], "Unassigned", (1,)),
                (
                    stereo.oracle.expected_smiles[0],
                    "Requested S",
                    (1,),
                ),
                ("C[C@H](Cl)Br", "Common R error", (1,)),
            ],
        ),
    ]

    figure = plt.figure(figsize=(10.8, 8.8))
    grid = figure.add_gridspec(
        3,
        4,
        height_ratios=[1.0, 1.25, 1.0],
        hspace=0.34,
        wspace=0.12,
        left=0.04,
        right=0.98,
        top=0.92,
        bottom=0.06,
    )
    figure.text(
        0.04,
        0.97,
        "Three structure-operation cases where valid text is not enough",
        ha="left",
        va="top",
        fontsize=15,
        weight="bold",
        color=INK,
    )
    figure.text(
        0.04,
        0.928,
        "Structures are rendered from the frozen task oracles and recorded model outputs.",
        ha="left",
        va="top",
        fontsize=9,
        color=MUTED,
    )

    row_title_y = [0.80, 0.57, 0.27]
    for row_index, (letter, title, panels) in enumerate(rows):
        span = 2 if len(panels) == 2 else (4 if len(panels) == 4 else 3)
        start = (4 - span) // 2
        figure.text(
            0.04,
            row_title_y[row_index],
            f"{letter}  {title}",
            ha="left",
            va="bottom",
            fontsize=9.2,
            weight="bold",
            color=TEAL_DARK,
        )
        for panel_index, (smiles, label, highlights) in enumerate(panels):
            axis = figure.add_subplot(grid[row_index, start + panel_index])
            axis.imshow(_molecule_image(smiles, highlight_atoms=highlights))
            axis.set_axis_off()
            axis.text(
                0.5,
                -0.02,
                label,
                transform=axis.transAxes,
                ha="center",
                va="top",
                fontsize=8.3,
                color=RED if "wrong" in label.lower() or "error" in label.lower() else MUTED,
                weight="bold" if "result" in label.lower() or "target" in label.lower() else "normal",
            )
    save_figure(figure, output)


def figure_application_comparison(results_path: Path, output: Path) -> None:
    payload = json.loads(results_path.read_text(encoding="utf-8"))
    rows = payload["rows"]
    models = list(dict.fromkeys(row["model"] for row in rows))
    model_labels = {
        "GLM-4-FlashX": "GLM\nFlashX",
        "Qwen3.8-Flash": "Qwen\n3.8 Flash",
        "gpt-6-astra": "GPT-6\nAstra",
    }
    scenarios = [
        ("all", "All application tasks", 12),
        ("p0_materials", "Materials · fusion", 4),
        ("p1_literature_audit", "Literature audit", 4),
        ("p2_chiral_analog", "Chiral analogs", 4),
    ]
    x = np.arange(len(models))
    width = 0.24
    figure, axes = plt.subplots(2, 2, figsize=(10, 7.8))
    figure.subplots_adjust(
        left=0.075,
        right=0.98,
        bottom=0.10,
        top=0.78,
        wspace=0.24,
        hspace=0.34,
    )
    figure.text(
        0.075,
        0.965,
        "Same molecular tasks, three agent interfaces",
        ha="left",
        va="top",
        fontsize=15,
        weight="bold",
        color=INK,
    )
    figure.text(
        0.075,
        0.922,
        "Frozen 12-task application suite · seed 0 · percentage of tasks solved",
        ha="left",
        va="top",
        fontsize=9,
        color=MUTED,
    )

    handles = []
    for axis, (scenario, title, total) in zip(axes.flat, scenarios, strict=True):
        for arm_index, arm in enumerate(ARM_ORDER):
            lookup = {
                row["model"]: row["success"] / row["total"] * 100
                for row in rows
                if row["scenario"] == scenario and row["arm"] == arm
            }
            values = [lookup.get(model, 0.0) for model in models]
            bars = axis.bar(
                x + (arm_index - 1) * width,
                values,
                width,
                color=ARM_COLORS[arm],
                edgecolor="white",
                linewidth=0.7,
                label=ARM_LABELS[arm],
            )
            handles.extend(bars[:1])
            for bar, value in zip(bars, values, strict=True):
                axis.text(
                    bar.get_x() + bar.get_width() / 2,
                    min(value + 2.2, 104),
                    f"{value:.0f}",
                    ha="center",
                    va="bottom",
                    fontsize=7.6,
                    color=INK,
                )
        axis.set_title(
            f"{title}  (n={total})",
            loc="left",
            fontsize=10,
            weight="bold",
            color=INK,
            pad=8,
        )
        axis.set_xticks(x, [model_labels.get(model, model) for model in models])
        axis.set_ylim(0, 112)
        axis.set_yticks([0, 25, 50, 75, 100])
        axis.set_ylabel("Semantic success (%)")
        axis.grid(axis="y", color="#E6E8EA", linewidth=0.7)
        axis.set_axisbelow(True)
        axis.spines["bottom"].set_color("#BEC4C8")
        axis.spines["left"].set_color("#BEC4C8")

    labels = [ARM_LABELS[arm] for arm in ARM_ORDER]
    legend = figure.legend(
        handles[:3],
        labels,
        loc="upper left",
        bbox_to_anchor=(0.075, 0.875),
        ncol=3,
        frameon=False,
        handlelength=1.2,
        columnspacing=1.4,
    )
    for text in legend.get_texts():
        text.set_color(MUTED)
    figure.text(
        0.075,
        0.015,
        "Application study is presentation evidence: one seed and four tasks per scenario.",
        ha="left",
        va="bottom",
        fontsize=8,
        color=MUTED,
    )
    save_figure(figure, output)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results-root", type=Path, default=DEFAULT_RESULTS_ROOT)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument(
        "--tasks",
        type=Path,
        default=(
            ROOT
            / "benchmarks"
            / "molhands_bench"
            / "data"
            / "test_coverage_tasks.jsonl"
        ),
    )
    args = parser.parse_args()
    configure_matplotlib()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    figure_interface(args.output_dir / "fig1_interface.svg")
    runs = load_model_runs(args.results_root)
    figure_model_matrix(runs, args.output_dir / "fig2_model_matrix.svg")
    figure_case_studies(args.tasks, args.output_dir / "fig3_case_studies.svg")
    figure_application_comparison(
        args.results_root
        / "application_comparison_20261203"
        / "application_results.json",
        args.output_dir / "fig4_application_scenarios.svg",
    )
    print(args.output_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
