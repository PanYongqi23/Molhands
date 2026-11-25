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

## Capabilities

| Operation | Backend |
| --- | --- |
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
conversion and assembly. It does not install MOLCANO's model-training stack.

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

# Equal atom-map numbers mark atoms that become the same atom after assembly.
# These three benzene fragments therefore produce phenanthrene, not a chain of
# three disconnected rings.
fragments = [
    "[c:1]1[c:2]cccc1",
    "[c:1]1[c:2]cc[c:3][c:4]1",
    "[c:3]1[c:4]cccc1",
]
phenanthrene = editor.fuse_fragments(fragments)

assert phenanthrene.molecular_formula == "C14H10"
assert phenanthrene.validation.aromatic_ring_count == 3
editor.inspect_candidate(phenanthrene.candidate_id)
editor.commit_batch([phenanthrene.candidate_id])
```

`inspect_candidate` returns atom and bond indices derived from the stored
canonical structure. Agents should pass those indices to atom or bond operations
instead of guessing an index from a drawing or another SMILES ordering.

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
- [Installation and backend notes](docs/INSTALLATION.md)
- [Development progress](docs/PROGRESS.md)
- [Development log](docs/DEVELOPMENT_LOG.md)
- [Third-party components](docs/THIRD_PARTY.md)

## Status

Version 0.1.0 is an initial functional release. RDKit operations, CReM-backed
fragment operations, MOLCANO-backed fused-ring assembly, candidate provenance,
batch commits, the Python API, CLI, MCP server, and companion skill are
implemented. Model-based MOLCANO de novo generation is not enabled without a
user-provided model checkpoint and training environment.

The current suite has 15 passing tests. It includes a genuine MOLCANO ring
assembly from three fragments, MCP tool discovery and invocation, CReM fragment
mutation, candidate lineage, and cross-batch duplicate rejection.
