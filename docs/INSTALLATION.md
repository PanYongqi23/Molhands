# Installation

MolHands has a lightweight core and optional chemistry backends.

## Lightweight core

Requirements:

- Python 3.11 or newer;
- RDKit;
- Pydantic.

From a checkout:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
```

This installs validation, local graph edits, candidate persistence, templates,
and the Python API. The following operations work without CReM or MOLCANO:

```text
register_reference
mutate_atom
change_bond
replace_substructure
inspect_candidate
compare_candidates
list_fragment_templates
register_template
commit_batch
list_batches
```

## MCP

Install the optional MCP server:

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[mcp]"
.\.venv\Scripts\molhands-mcp.exe
```

The MCP process can start with only the core. Optional tools report their
backend as unavailable until the corresponding extra is installed.

## CReM fragment operations

Install the CReM extra:

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[crem]"
```

Configure an existing database:

```powershell
.\.venv\Scripts\molhands.exe data use-fragment-db "C:\data\fragments.db" --scope all
```

Or download the pinned standard ChEMBL starter database:

```powershell
.\.venv\Scripts\molhands.exe data install-standard-fragment-db
```

The download is approximately 159 MB compressed. See
[fragment library](FRAGMENT_LIBRARY.md) for its source, checksum, license, and
version.

## MOLCANO fused-ring operations

MOLCANO is installed from its upstream repository and is not bundled.

On Windows:

```powershell
.\scripts\install-molcano.ps1
```

Or install MolHands with both optional backends:

```powershell
.\scripts\install.ps1 -Full
```

The script uses the pinned MOLCANO commit documented in the installer and
installs only the converter and deterministic assembly dependencies. It does
not install MOLCANO's model-training stack.

On other platforms, install MOLCANO from upstream, then install MolHands with:

```bash
python -m pip install -e ".[full]"
```

## Windows installer options

Default core plus MCP:

```powershell
.\scripts\install.ps1
```

Add CReM:

```powershell
.\scripts\install.ps1 -WithCrem
```

Add MOLCANO:

```powershell
.\scripts\install.ps1 -WithMolcano
```

Add both and the standard fragment database:

```powershell
.\scripts\install.ps1 -Full
```

Skip the large fragment download while keeping CReM installed:

```powershell
.\scripts\install.ps1 -WithCrem -SkipFragmentDatabase
```

## Development

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check src tests benchmarks examples
```

Tests that require CReM or MOLCANO are skipped when those optional dependencies
are not installed.

The OpenAI-compatible model benchmark uses the Python standard library and does
not require another package extra. Configure its endpoint and key through
environment variables, then follow [EVALUATION.md](EVALUATION.md). Replay uses
checked-in submissions and requires no API credentials:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench replay `
  --input benchmarks\results\model_runs\gpt-5.6-luna_20261202_full_v1.2\results.json `
  --output benchmarks\results\model_runs\current-replay
```

## Verification

```powershell
.\.venv\Scripts\molhands.exe doctor
```

The core should report RDKit as available and `ready=true` in the `general`
profile. Optional backend status is reported separately.

## Agent Skill

The companion Skill is optional and contains usage guidance rather than a
second implementation:

```powershell
$skillRoot = if ($env:CODEX_HOME) {
    Join-Path $env:CODEX_HOME "skills"
} else {
    Join-Path $env:USERPROFILE ".codex\skills"
}
Copy-Item -Recurse .\skills\molhands (Join-Path $skillRoot "molhands")
```

Register the MCP server with
[`examples/mcp-config.json`](../examples/mcp-config.json).
