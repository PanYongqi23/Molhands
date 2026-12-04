# MolHands short-paper workspace

Status: **workshop / short-paper draft, not peer reviewed**.

- `MolHands-short-paper.md`: current English manuscript draft.
- `references.bib`: verified bibliography entries.
- `FIGURE_TABLE_PLAN.md`: mapping from manuscript figures/tables to checked-in
  result artifacts.

The draft is built from the frozen project evidence dated 2026-12-03/04. It must
not be submitted as a multi-seed ranking: the unified 70-task matrix is seed 0,
the local-edit and ring-fusion holdouts include three seeds, and the application
study is a one-seed presentation experiment.

## Build the DOCX and PDF preview

Pandoc is required. On Windows with Word and `pywin32` installed, the build
script also refreshes the PDF preview:

```powershell
.\.venv\Scripts\python.exe scripts\build_short_paper.py
```

## Evidence that remains missing for a stronger submission

The current short paper is an interface and benchmark study. Before a full
submission, add an ablation that preserves typed chemistry tools while removing
stable lineage/provenance/batch semantics, plus CReM and broader fused-topology
holdouts. These are documented as limitations rather than silently inferred.
