"""Validate release metadata, evidence, and common credential leaks."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_FILES = [
    "README.md",
    "LICENSE",
    "NOTICE",
    "CHANGELOG.md",
    "CITATION.cff",
    "CONTRIBUTING.md",
    "MANIFEST.in",
    "SECURITY.md",
    "docs/RELEASE_NOTES_v0.3.0a1.md",
    "docs/RELEASE_CHECKLIST.md",
    "reports/MolHands_v0.3.0a1_release_report.md",
    "reports/MolHands_v0.3.0a1_release_report.docx",
    "reports/MolHands_v0.3.0a1_release_report.pdf",
    "reports/MolHands_v0.3.0a1_release_report.html",
    "reports/release_report.css",
    "paper/MolHands-short-paper.md",
    "paper/MolHands-short-paper.docx",
    "paper/MolHands-short-paper.pdf",
]

REQUIRED_RELEASE_ASSETS = [
    "docs/assets/release/molhands-cover.png",
    "docs/assets/release/social-preview.png",
    "docs/assets/release/art/qwen-release-hero.png",
    "docs/assets/release/art/qwen-release-hero.json",
    "docs/assets/release/art/molecular-graph-resolution.png",
    "docs/assets/release/art/molecular-graph-resolution.json",
    "reports/release_assets/fig1_interface.png",
    "reports/release_assets/fig2_model_matrix.png",
    "reports/release_assets/fig3_case_studies.png",
    "reports/release_assets/fig4_application_scenarios.png",
]

SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9_-]{16,}"),
    re.compile(r"Bearer\s+[A-Za-z0-9._-]{20,}"),
    re.compile(
        r"(?:api[_-]?key|secret|token)\s*[:=]\s*['\"]?"
        r"[A-Za-z0-9._-]{24,}",
        re.IGNORECASE,
    ),
]
SCAN_SUFFIXES = {
    ".json",
    ".jsonl",
    ".md",
    ".ps1",
    ".py",
    ".toml",
    ".txt",
    ".yaml",
    ".yml",
}
SKIP_PARTS = {".git", ".venv", "build", "dist", "__pycache__"}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _version_check(errors: list[str]) -> str | None:
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    match = re.search(r'^version\s*=\s*"([^"]+)"', pyproject, re.MULTILINE)
    if not match:
        errors.append("pyproject.toml has no static project version")
        return None
    version = match.group(1)
    init = (ROOT / "src" / "molhands" / "__init__.py").read_text(encoding="utf-8")
    init_match = re.search(r'__version__\s*=\s*"([^"]+)"', init)
    if not init_match or init_match.group(1) != version:
        errors.append("src/molhands/__init__.py version does not match pyproject.toml")
    citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    if f'version: "{version}"' not in citation:
        errors.append("CITATION.cff version does not match pyproject.toml")
    return version


def _secret_scan(errors: list[str], warnings: list[str]) -> int:
    scanned = 0
    try:
        candidates = subprocess.run(
            [
                "git",
                "-C",
                str(ROOT),
                "ls-files",
                "--cached",
                "--others",
                "--exclude-standard",
            ],
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
        ).stdout.splitlines()
    except (OSError, subprocess.CalledProcessError) as exc:
        warnings.append(f"Git file discovery failed; using filesystem fallback: {exc}")
        candidates = [
            str(path.relative_to(ROOT))
            for path in ROOT.rglob("*")
            if path.is_file()
        ]
    for relative in candidates:
        path = ROOT / relative
        if not path.is_file() or path.suffix.lower() not in SCAN_SUFFIXES:
            continue
        if any(part in SKIP_PARTS for part in path.parts):
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError as exc:
            warnings.append(f"could not read {path.relative_to(ROOT)}: {exc}")
            continue
        scanned += 1
        for pattern in SECRET_PATTERNS:
            if pattern.search(text):
                errors.append(
                    f"possible credential in {path.relative_to(ROOT)} "
                    f"matched {pattern.pattern}"
                )
    return scanned


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--require-release-assets",
        action="store_true",
        help="Require generated report figures and artwork.",
    )
    args = parser.parse_args()

    errors: list[str] = []
    warnings: list[str] = []
    for relative in REQUIRED_FILES:
        if not (ROOT / relative).is_file():
            errors.append(f"missing required file: {relative}")
    if args.require_release_assets:
        for relative in REQUIRED_RELEASE_ASSETS:
            if not (ROOT / relative).is_file():
                errors.append(f"missing release asset: {relative}")

    version = _version_check(errors)
    scanned = _secret_scan(errors, warnings)
    evidence = ROOT / "benchmarks" / "results"
    evidence_files = [path for path in evidence.rglob("*") if path.is_file()]
    evidence_size = sum(path.stat().st_size for path in evidence_files)
    result = {
        "ok": not errors,
        "version": version,
        "secret_scanned_text_files": scanned,
        "evidence_files": len(evidence_files),
        "evidence_mib": round(evidence_size / 1024**2, 2),
        "cover_sha256": (
            _sha256(ROOT / "docs/assets/release/molhands-cover.png")
            if (ROOT / "docs/assets/release/molhands-cover.png").exists()
            else None
        ),
        "warnings": warnings,
        "errors": errors,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
