"""Build the release short-paper DOCX and, on Windows, its PDF preview."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "paper" / "MolHands-short-paper.md"
DOCX = SOURCE.with_suffix(".docx")
PDF = SOURCE.with_suffix(".pdf")
BIBLIOGRAPHY = ROOT / "paper" / "references.bib"


def build_docx() -> None:
    pandoc = shutil.which("pandoc")
    if not pandoc:
        raise RuntimeError("Pandoc is required to build the short paper.")
    subprocess.run(
        [
            pandoc,
            str(SOURCE),
            "--citeproc",
            "--bibliography",
            str(BIBLIOGRAPHY),
            "--resource-path",
            str(ROOT),
            "--standalone",
            "-o",
            str(DOCX),
        ],
        check=True,
        cwd=SOURCE.parent,
    )


def export_pdf_with_word() -> None:
    if sys.platform != "win32":
        print("PDF export skipped: Microsoft Word automation is Windows-only.")
        return
    try:
        import win32com.client  # type: ignore[import-not-found]
    except ImportError as exc:
        raise RuntimeError("Install pywin32 to export the PDF preview.") from exc

    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    try:
        document = word.Documents.Open(str(DOCX), False, True)
        try:
            document.SaveAs2(str(PDF), 17)
        finally:
            document.Close(False)
    finally:
        word.Quit()


def main() -> int:
    build_docx()
    export_pdf_with_word()
    print(DOCX)
    if PDF.exists():
        print(PDF)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
