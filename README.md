# MolHands

MolHands gives AI agents reliable hands for operating on molecular structures.

It is an agent-first molecular structure operation layer. An Agent chooses a
typed operation, a chemistry backend constructs the structure, and MolHands
returns a verified candidate ID with its canonical hash, parent lineage, and
operation provenance.

## Why

Raw SMILES generation has two common failure modes:

1. the SMILES is invalid;
2. the SMILES is valid but does not implement the requested edit.

MolHands keeps model-authored SMILES from becoming trusted proposals. Follow-up
operations use candidate IDs and stable atom, bond, or fusion-edge IDs. Formal
batches are validated, deduplicated, and committed atomically.

## Scope

The stable core covers connected organic and small-molecule graphs supported by
RDKit. CReM fragment editing and MOLCANO fused-ring construction are optional
backend capabilities. See [public scope and operation maturity](docs/SCOPE.md)
for the current chemical boundary.

MolHands performs computational structure operations. It does not establish
experimental synthesis feasibility.

## Install

The lightweight core requires Python 3.11 or newer and installs RDKit,
validation, local graph edits, the candidate registry, and the Python API:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
```

Add the MCP server:

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[mcp]"
```

Add CReM fragment operations:

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[crem]"
```

On Windows, the bootstrap script installs the core plus MCP by default:

```powershell
.\scripts\install.ps1
```

Optional variants:

```powershell
.\scripts\install.ps1 -WithCrem
.\scripts\install.ps1 -WithMolcano
.\scripts\install.ps1 -Full
```

MOLCANO is installed separately because it is not distributed as a standalone
PyPI dependency. See [installation](docs/INSTALLATION.md) and
[third-party components](docs/THIRD_PARTY.md).

## Check

```powershell
.\.venv\Scripts\molhands.exe doctor
```

The report distinguishes required core capabilities from optional backends.

## Examples

- [`01_atom_edit.py`](examples/01_atom_edit.py): stable atom index editing;
- [`02_fragment_candidates.py`](examples/02_fragment_candidates.py): CReM
  fragment candidates;
- [`03_fused_ring.py`](examples/03_fused_ring.py): edge-aware MOLCANO fusion;
- [`04_rejected_edit.py`](examples/04_rejected_edit.py): safe rejection of an
  invalid operation.

Run an example from the checkout:

```powershell
.\.venv\Scripts\python.exe examples\01_atom_edit.py
```

The fragment and fused-ring examples require their optional backends.

## Python API

```python
from molhands import MolHands

editor = MolHands()
parent = editor.register_reference("c1ccccc1", label="benzene")
pyridine = editor.mutate_atom(
    parent.candidate_id,
    atom_index=0,
    new_element="N",
)
editor.commit_batch([pyridine.candidate_id])
```

`inspect_candidate` returns atom and bond indices derived from the stored
canonical structure. Agents should pass those indices to later operations
instead of guessing an index from another SMILES ordering.

## MCP

The MCP server exposes the operation surface to any compatible Agent client:

```powershell
.\.venv\Scripts\molhands-mcp.exe
```

See [`examples/mcp-config.json`](examples/mcp-config.json) for a client
configuration. The companion usage guide lives at
[`skills/molhands`](skills/molhands).

## Benchmark

The development benchmark contains 58 generated tasks across atom edits, bond
edits, substructure replacement, fused-ring construction, bounded search, and
safe rejection.

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench run
```

The runner validates task oracles with known-target and direct-operation
baselines and uses parent-copy and shuffled-target baselines as negative
controls. See
[`benchmarks/molhands_bench/README.md`](benchmarks/molhands_bench/README.md) and
[`benchmarks/molhands_bench/data/dev_tasks.jsonl`](benchmarks/molhands_bench/data/dev_tasks.jsonl)
for the versioned task data.

These deterministic baselines validate the task file and scoring flow; they are
not model-performance results.

The benchmark also includes paired `freeform`, `checked`, and `molhands`
submission adapters for OpenAI-compatible models, with raw-call telemetry and
offline replay:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench model-run `
  --model gpt-5.6-luna `
  --workers 6
```

See [the evaluation guide](docs/EVALUATION.md) for API configuration,
oracle-isolation rules, and current development results.

## Project documents

- [Public scope and operation maturity](docs/SCOPE.md)
- [Purpose and positioning](docs/PURPOSE.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Operation contract](docs/OPERATIONS.md)
- [Fragment library](docs/FRAGMENT_LIBRARY.md)
- [Installation and backend notes](docs/INSTALLATION.md)
- [Open-source evaluation plan](docs/ACTION_PLAN.md)
- [Paired LLM evaluation](docs/EVALUATION.md)
- [Third-party components](docs/THIRD_PARTY.md)
- [Development progress](docs/PROGRESS.md)
- [Archived pilot](docs/archive/AGENT_HALLUCINATION_PILOT.md)

## License

MolHands core code is released under the MIT License. Optional third-party
software and data retain their own licenses. In particular, MOLCANO is installed
from upstream and has inconsistent license metadata; see
[third-party components](docs/THIRD_PARTY.md) before redistribution or
commercial use.
