# MolHands

MolHands gives AI agents reliable hands for operating on molecular structures.

It is an agent-first molecular structure operation layer. Agents choose
high-level operations such as fragment replacement, linking, ring closure, or
fused-ring assembly. MolHands executes those operations with deterministic
chemistry tools, returns a verified candidate ID, and only commits batches that
pass structure validation and duplicate checks.

## Why

Raw SMILES generation has two common failure modes:

1. The generated SMILES is invalid.
2. The SMILES is valid but does not implement the edit described by the model.

MolHands prevents an agent from submitting free-form SMILES as a trusted
proposal. The chemistry backend creates the structure, and the final proposal
references a candidate ID bound to its canonical structure hash and provenance.

## Scope

MolHands is for computational structure operations. It does not judge whether a
molecule can be synthesized experimentally.

The CHANCE research profile requires MOLCANO for fused-ring decomposition and
assembly. MOLCANO is optional for other projects.

## Fragment data

MolHands separates two kinds of fragment data:

- A bundled, versioned library of 36 aromatic ring templates. These templates
  carry graph-derived C-C, C-N, and N-N fusion sites and are translated by
  MolHands into MOLCANO junction notation. Bridgehead and non-peripheral sites
  are included rather than filtered out in advance.
- An external CReM fragment database for mutation, growth, linking, and
  substituent exploration. The installer uses an existing configured ChEMBL
  database when it finds one; otherwise it downloads the official compressed
  159 MB `chembl22_sa2_hac12` starter database.

The default download is kept outside Git and verified against its pinned size
and MD5. See [fragment library](docs/FRAGMENT_LIBRARY.md).

## Capabilities

| Operation | Backend |
| --- | --- |
| `list_fragment_templates` | MolHands template library |
| `register_template` | RDKit reference registration |
| `fuse_candidate_with_template` | RDKit edge selection + MOLCANO |
| `search_fused_cores` | bounded template search + MOLCANO |
| `replace_substructure` | RDKit |
| `mutate_atom` | RDKit |
| `change_bond` | RDKit |
| `mutate_fragment` | CReM |
| `grow_fragment` | CReM |
| `link_fragments` | CReM |
| `make_cycle` | CReM |
| `decompose_structure` | MOLCANO |
| `fuse_fragments` | MOLCANO |
| `commit_batch` | MolHands validation and SQLite state |

## Install

Windows is the currently validated platform:

```powershell
.\scripts\install.ps1
```

The install script creates `.venv/`, installs MolHands, clones MOLCANO into
`.deps/MOLCANO`, and installs only the MOLCANO components required for structure
conversion and assembly. It also detects a configured local CReM database, or
downloads the standard starter database when none is available. It does not
install MOLCANO's model-training stack.

For a general installation without MOLCANO:

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[mcp,dev]"
```

## Check

```powershell
.\.venv\Scripts\molhands.exe doctor
```

For the CHANCE profile:

```powershell
$env:MOLHANDS_PROFILE = "chance"
.\.venv\Scripts\molhands.exe doctor
```

MOLCANO is mandatory in this profile. MolHands fails explicitly if it is
unavailable.

## Python API

```python
from molhands import MolHands

editor = MolHands(profile="chance")

templates = editor.list_fragment_templates(query="thiophene")
candidates = editor.search_fused_cores(
    seed_template_id="benzene",
    template_ids=["benzene", "pyridine", "thiophene"],
    min_rings=2,
    max_rings=3,
    max_results=10,
)

editor.inspect_candidate(candidates[0].candidate_id)
editor.commit_batch([candidate.candidate_id for candidate in candidates[:3]])
```

`inspect_candidate` returns atom and bond indices derived from the stored
canonical structure. Agents should pass those indices to atom or bond operations
instead of guessing an index from a drawing or another SMILES ordering.

For an explicit edge-level edit, list a template's `fusion_edges`, register it,
then call `fuse_candidate_with_template` with the selected candidate and template
edge IDs.

## MCP

The MCP server is the primary Agent interface:

```powershell
.\.venv\Scripts\molhands-mcp.exe
```

Example client configuration:

```json
{
  "mcpServers": {
    "molhands": {
      "command": "C:\\path\\to\\molhands\\.venv\\Scripts\\molhands-mcp.exe",
      "args": [],
      "env": {
        "MOLHANDS_PROFILE": "chance"
      }
    }
  }
}
```

Replace `C:\path\to\molhands` with the checkout location. The same example is
available in [`examples/mcp-config.json`](examples/mcp-config.json).

The companion Agent Skill lives at [`skills/molhands`](skills/molhands).
Copy that directory into the Agent's skills directory and configure the MCP
server from the example above.

## Project documents

- [Purpose and positioning](docs/PURPOSE.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Operation contract](docs/OPERATIONS.md)
- [Fragment library](docs/FRAGMENT_LIBRARY.md)
- [Installation and backend notes](docs/INSTALLATION.md)
- [Development progress](docs/PROGRESS.md)
- [Development log](docs/DEVELOPMENT_LOG.md)
- [Third-party components](docs/THIRD_PARTY.md)
- [Agent hallucination pilot](docs/AGENT_HALLUCINATION_EVAL.md)

## Status

Version 0.2.2 adds the generic template library, edge-aware fused-core
construction, bounded combinatorial search, dataset installation, and workspace
data configuration. RDKit operations, CReM-backed
fragment operations, MOLCANO-backed fused-ring assembly, candidate provenance,
batch commits, the Python API, CLI, MCP server, and companion skill are
implemented. Model-based MOLCANO de novo generation is not enabled without a
user-provided model checkpoint and training environment.

MOLCANO's deterministic converter and fusion path does not require model
weights. The optional checkpoint would add a learned proposal prior, not a
replacement for MolHands validation.

The current suite has 28 passing tests. It includes a genuine MOLCANO ring
assembly from three fragments, MCP tool discovery and invocation, CReM fragment
mutation, candidate lineage, and cross-batch duplicate rejection.
