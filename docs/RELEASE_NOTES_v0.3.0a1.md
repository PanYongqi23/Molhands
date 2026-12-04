# MolHands 0.3.0a1

MolHands 0.3.0a1 is the first public developer-preview candidate of a typed
molecular operation layer for AI agents.

## Highlights

- Stable candidate IDs, parent lineage, graph differences, and provenance.
- RDKit-only atom, bond, replacement, and tetrahedral R/S operations.
- Optional CReM fragment editing and MOLCANO fused-ring construction.
- MCP adapter and companion Agent Skill.
- Frozen 70-task evaluation matrix and a separate 12-task application suite.
- Reproducible release report and short-paper draft.
- Word, PDF, self-contained HTML, SVG/PNG figures, and generation manifests.
- Tested Windows and Linux packaging for Python 3.11 and 3.12.

## What the release demonstrates

The strongest evidence is on ring fusion and tetrahedral stereochemistry.
MolHands completed all 12 fused-ring tasks and all 15 stereochemistry tasks for
every model in the unified seed-zero matrix.

The release does **not** establish uniform superiority over a competent generic
RDKit MCP surface. Local edits overlap substantially, and multistep outcomes
remain dependent on model planning.

## Install

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m pip install -e ".[mcp]"
.\.venv\Scripts\molhands.exe doctor
```

## Scope

MolHands constructs and verifies molecular graphs. It does not establish
synthesis feasibility, device performance, binding affinity, or any other
downstream scientific property.

## Verification

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check src tests benchmarks examples
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench audit-coverage
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench.application_suite audit
```
