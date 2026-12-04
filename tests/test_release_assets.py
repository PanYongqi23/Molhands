"""Release-facing metadata and generated documentation checks."""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "MolHands_v0.3.0a1_release_report.md"


def test_release_version_is_consistent() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    version = project["project"]["version"]
    init_text = (ROOT / "src" / "molhands" / "__init__.py").read_text(encoding="utf-8")
    citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")

    assert version == "0.3.0a1"
    assert f'__version__ = "{version}"' in init_text
    assert f'version: "{version}"' in citation


def test_release_report_image_links_resolve() -> None:
    text = REPORT.read_text(encoding="utf-8")
    targets = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text)

    assert targets
    assert "\x08" not in text
    for target in targets:
        assert not target.startswith(("http://", "https://"))
        assert (REPORT.parent / target).is_file(), target


def test_release_figures_and_artwork_exist() -> None:
    paths = [
        ROOT / "docs/assets/release/molhands-cover.png",
        ROOT / "docs/assets/release/social-preview.png",
        ROOT / "docs/assets/release/art/qwen-release-hero.png",
        ROOT / "docs/assets/release/art/qwen-release-hero.json",
        ROOT / "docs/assets/release/art/molecular-graph-resolution.png",
        ROOT / "docs/assets/release/art/molecular-graph-resolution.json",
        ROOT / "reports/release_assets/fig1_interface.svg",
        ROOT / "reports/release_assets/fig2_model_matrix.svg",
        ROOT / "reports/release_assets/fig3_case_studies.svg",
        ROOT / "reports/release_assets/fig4_application_scenarios.svg",
        ROOT / "reports/MolHands_v0.3.0a1_release_report.html",
        ROOT / "reports/MolHands_v0.3.0a1_release_report.pdf",
        ROOT / "paper/MolHands-short-paper.pdf",
    ]
    for path in paths:
        assert path.is_file(), path
        assert path.stat().st_size > 0, path


def test_standalone_html_embeds_report_images() -> None:
    html = (
        ROOT / "reports/MolHands_v0.3.0a1_release_report.html"
    ).read_text(encoding="utf-8")

    assert html.count("data:image/") >= 5
    assert "MolHands 0.3.0a1 开发者预览" in html
