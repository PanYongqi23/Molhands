# Contributing

MolHands is currently a developer preview. Issues and focused pull requests are
welcome, especially reports from real Agent integrations and installed packages.

## Development setup

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check src tests benchmarks examples scripts
```

Use `.[report]` when regenerating the illustrated report:

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[report]"
.\.venv\Scripts\python.exe scripts\generate_release_figures.py
.\.venv\Scripts\python.exe scripts\build_release_report.py
```

## Change expectations

- Preserve candidate IDs, graph-derived indices, and operation provenance.
- Do not treat a valid SMILES as evidence that an edit is correct.
- Add regression coverage for changes to the public operation contract.
- Do not describe a structurally valid candidate as synthesizable or
  experimentally effective.
- Do not commit API keys, private keys, generated local databases, or raw
  credentials.
- Keep frozen evaluation tasks immutable unless intentionally starting a new
  evaluation cycle.

## Pull requests

Describe the user-visible behavior, validation commands, affected task/data
versions, and any changes to scientific claims. Result-table changes should
identify the exact run artifacts rather than copying unexplained numbers.
