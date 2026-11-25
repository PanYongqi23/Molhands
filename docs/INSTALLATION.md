# Installation

## Validated environment

- Windows
- Python 3.12
- RDKit 2025.09.1
- CReM 0.3.2
- MCP Python SDK 2.3
- MOLCANO upstream commit `fb606b549c7dfd0974ef9a2508ad71f669aff169`

## One command

```powershell
.\scripts\install.ps1
```

The script installs:

```text
MolHands + CReM/ML dependencies
MOLCANO source in .deps/MOLCANO
MOLCANO's bundled t-SMILES
MOLCANO's bundled chemicalgof
CReM fragment database, or configures an existing detected database
```

MOLCANO's own `pyproject-deps.txt` includes the full training stack
(Transformers, TRL, CUDA packages, and related libraries). MolHands only needs
its converter and fragment-assembly code, so those heavy training dependencies
are deliberately not installed.

## MOLCANO dependency note

The bundled chemicalgof wheel declares an older RDKit pin. MolHands follows the
upstream MOLCANO README guidance and installs chemicalgof without dependencies,
then keeps a modern RDKit compatible with CReM. The converter is covered by the
integration tests.

## Verification

```powershell
$env:MOLHANDS_PROFILE = "chance"
.\.venv\Scripts\molhands.exe doctor
.\.venv\Scripts\python.exe -m pytest
```

Expected current test result:

```text
25 passed
```

`pip check` will report conflicts for MOLCANO's full training stack. This is
intentional: MolHands installs only the converter and assembly dependencies.
Runtime imports and MOLCANO integration tests must pass instead.

## Fragment databases

The installer checks these sources in order:

1. `-CremDb <path>`;
2. `MOLHANDS_CHANCE_CREM_DB`;
3. `MOLHANDS_CREM_DB`;
4. a known existing local ChEMBL CReM database;
5. the standard downloader.

The standard download is the official compressed
`chembl22_sa2_hac12.db.gz` (158,942,242 bytes). It is verified and extracted to
`.molhands/crem_fragments.db`. It is never committed to Git.

To skip the potentially large download:

```powershell
.\scripts\install.ps1 -SkipFragmentDatabase
```

To use an existing database explicitly:

```powershell
.\scripts\install.ps1 -CremDb "E:\data\chembl.db"
```

The standard and current local ChEMBL33 databases are CReM v0. They support
fragment mutation, growth, and linking. Ring closure requires CReM v1;
fused-ring construction uses MOLCANO instead.

## Agent Skill

The companion Skill is a directory that can be installed directly:

```powershell
$skillRoot = if ($env:CODEX_HOME) {
    Join-Path $env:CODEX_HOME "skills"
} else {
    Join-Path $env:USERPROFILE ".codex\skills"
}
Copy-Item -Recurse .\skills\molhands (Join-Path $skillRoot "molhands")
```

Register the MCP server in the Agent client using
[`examples/mcp-config.json`](../examples/mcp-config.json). The Skill teaches the
Agent when to use the tools; the MCP server executes and verifies operations.
