"""Plot the frozen application benchmark comparison."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ARMS = [
    ("freeform", "Free-form SMILES", "#b8bec5"),
    ("rdkit_mcp", "Generic RDKit MCP", "#d49b63"),
    ("molhands", "MolHands", "#147d68"),
]
SCENARIOS = [
    ("all", "All application tasks"),
    ("p0_materials", "P0 Materials"),
    ("p1_literature_audit", "P1 Literature audit"),
    ("p2_chiral_analog", "P2 Chiral analog"),
]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    payload = json.loads(args.input.read_text(encoding="utf-8"))
    rows = payload["rows"]
    models = list(dict.fromkeys(row["model"] for row in rows))
    model_labels = {
        "GLM-4-FlashX": "GLM\nFlashX",
        "Qwen3.8-Flash": "Qwen\n3.8 Flash",
        "gpt-6-astra": "GPT-6\nAstra",
    }
    x = np.arange(len(models))
    width = 0.25

    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "axes.titlesize": 11,
            "axes.labelsize": 9,
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )
    figure, axes = plt.subplots(2, 2, figsize=(10, 7), constrained_layout=True)
    for axis, (scenario, title) in zip(axes.flat, SCENARIOS, strict=True):
        for index, (arm, label, color) in enumerate(ARMS):
            lookup = {
                row["model"]: row["success_rate"] * 100
                for row in rows
                if row["scenario"] == scenario and row["arm"] == arm
            }
            values = [lookup.get(model, 0.0) for model in models]
            bars = axis.bar(
                x + (index - 1) * width,
                values,
                width,
                label=label,
                color=color,
                edgecolor="white",
                linewidth=0.7,
            )
            for bar, value in zip(bars, values, strict=True):
                axis.text(
                    bar.get_x() + bar.get_width() / 2,
                    value + 2,
                    f"{value:.0f}",
                    ha="center",
                    va="bottom",
                    fontsize=8,
                )
        axis.set_title(title, loc="left", fontweight="bold")
        axis.set_xticks(x, [model_labels.get(model, model) for model in models])
        axis.set_ylim(0, 112)
        axis.set_yticks([0, 25, 50, 75, 100])
        axis.set_ylabel("Semantic success (%)")
        axis.grid(axis="y", color="#e5e7eb", linewidth=0.7)
        axis.set_axisbelow(True)

    handles, labels = axes.flat[0].get_legend_handles_labels()
    figure.legend(handles, labels, loc="upper center", ncol=3, frameon=False)
    figure.suptitle(
        "Same molecular edit tasks, three agent interfaces",
        fontsize=15,
        fontweight="bold",
        y=1.04,
    )
    for suffix in ("png", "svg"):
        figure.savefig(
            args.output_dir / f"application_comparison.{suffix}",
            dpi=240 if suffix == "png" else None,
            bbox_inches="tight",
        )
    plt.close(figure)
    print(args.output_dir / "application_comparison.png")


if __name__ == "__main__":
    main()
