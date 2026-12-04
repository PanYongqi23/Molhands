# Release checklist

## Freeze

- [ ] Confirm the version in `pyproject.toml`, `src/molhands/__init__.py`, and
  `CITATION.cff` agrees.
- [ ] Review all modified and untracked files.
- [ ] Run the secret scan.
- [ ] Confirm task lock files match the documented hashes.
- [ ] Confirm the full evidence artifact does not include credentials or local
  state databases.
- [ ] Update `CHANGELOG.md` and release notes.

## Verification

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check src tests benchmarks examples
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench audit-coverage
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench.application_suite audit
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench audit-fusion
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench audit-multistep
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench audit-stereo
.\.venv\Scripts\python.exe -m scripts.release_check
```

## Reproducible artifacts

```powershell
.\.venv\Scripts\python.exe scripts\generate_release_figures.py
.\.venv\Scripts\python.exe scripts\build_release_report.py
python -m build
```

Check the wheel/sdist in a clean Python 3.11 and 3.12 environment on the tested
operating systems.

## Public-facing review

- [ ] README describes install, quick start, supported scope, and limitations.
- [ ] The report does not claim that local edits uniquely outperform a generic
  RDKit MCP.
- [ ] Single-seed and multi-seed results are labeled correctly.
- [ ] Generated artwork is identified as non-scientific artwork.
- [ ] The MOLCANO redistribution boundary remains explicit.
- [ ] CI is green on the exact tagged commit.

## Publish

- [ ] Commit the release snapshot.
- [ ] Push the commit and tag `v0.3.0a1`.
- [ ] Verify the tag-triggered release workflow.
- [ ] Attach wheel, sdist, checksums, evidence archive, report, and paper draft.
- [ ] Announce only the claims supported by the frozen evidence.
