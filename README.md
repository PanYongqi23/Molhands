# MolHands

MolHands gives AI agents reliable hands for operating on molecular structures.

It is an agent-first molecular structure operation layer. An Agent chooses a
typed operation, a chemistry backend constructs the structure, and MolHands
returns a verified candidate ID with its canonical hash, parent lineage, and
operation provenance.

Current release: **0.3.0a1 developer preview**.

[Release notes](docs/RELEASE_NOTES_v0.3.0a1.md) ·
[illustrated report: HTML](reports/MolHands_v0.3.0a1_release_report.html) ·
[PDF](reports/MolHands_v0.3.0a1_release_report.pdf) ·
[benchmark data and replay](docs/PAPER_RESULTS.md)

## Can a valid molecule still be the wrong edit?

A model can return a perfectly readable structure after leaving the original
oxygen in place. MolHands lets the model choose a site and an operation,
then checks the resulting graph and records exactly what changed.

![A parent molecule, a typed edit and the verified child graph](reports/release_assets/paper_fig1_architecture.png)

### Exact edits on 70 tasks

Three models ran each task with three seeds. Each interface received the
same 630 tests, including ring fusion, stereochemistry and multistep edits.

| Interface | Exact outcomes | Success |
| --- | ---: | ---: |
| Free-form SMILES | 250/630 | 39.7% |
| Generic RDKit MCP | 301/630 | 47.8% |
| MolHands | 597/630 | 94.8% |

[Figure 2 · How edits fail](reports/release_assets/paper_fig2_failure.png) ·
[Figure 3 · Effects of molecular size and edit sequence length](reports/release_assets/paper_fig4_effect_boundary.png)

### What changes downstream?

With 40 photovoltaic targets and three models, each MolHands configuration
retrieved the intended experimental record in **120/120** trials. Free-form
SMILES retrieved 67/120. In the example below, replacing oxygen with sulfur
recovers a published efficiency measurement. The value comes from an OPV-DB
lookup.

![Figure 4. A single-atom change retrieves the intended OPV-DB record](reports/release_assets/paper_fig6_applications.png)

[Explore the results and run the offline checks](docs/PAPER_RESULTS.md)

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
backend capabilities. Tetrahedral R/S stereocenters can be assigned, inverted,
or cleared; double-bond E/Z editing remains future work. See
[public scope and operation maturity](docs/SCOPE.md) for the current chemical
boundary.

MolHands performs computational structure operations. It does not establish
experimental synthesis feasibility.

## Application showcases

MolHands is demonstrated through three end-to-end workflows:

- **Materials:** extend a known aromatic core into audit-ready fused-ring
  candidates and hand them to an external property model or DFT;
- **Literature audit:** turn a paper/patent structure claim into a verified
  edit, actual graph diff, or explicit rejection;
- **Chiral analogs:** assign, invert, clear, and independently audit R/S
  stereochemistry.

![MolHands fused-ring candidate showcase](docs/assets/application_scenarios/p0_materials_candidates.svg)

The frozen 12-task application comparison evaluates the same tasks through
free-form SMILES, a conventional RDKit MCP surface, and MolHands:

| Model | Free-form | Generic RDKit MCP | MolHands |
| --- | ---: | ---: | ---: |
| GLM-4-FlashX | 1/12 | 3/12 | 12/12 |
| Qwen3.8-Flash | 4/12 | 6/12 | 12/12 |
| GPT-6-Astra | 8/12 | 8/12 | 12/12 |

The strongest gap is materials fused-ring construction, where all three models
score `12/12` with MolHands but at most `1/4` per model with either baseline.
See the [application scenarios](docs/APPLICATION_SCENARIOS.md) for methods,
limits, generated images, and reproduction commands. These are
structure-construction results, not molecule-performance or synthesizability
claims.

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

The release is tested on Windows and Linux with Python 3.11 and 3.12. macOS is
not part of the first-preview support claim.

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
  invalid operation;
- [`05_multistep_stereo.py`](examples/05_multistep_stereo.py): chained
  stereocenter inversion and atom mutation with candidate lineage.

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
safe rejection. A frozen local-edit holdout contains 28 real functional-molecule
atom, bond, replacement, and rejection tasks covering non-fullerene acceptors,
TADF emitters, electrolytes, natural products, sugars, lipids, and small
peptides. A separate 12-task frozen ring-fusion holdout covers C-C, C-N, and
N-N edge fusion. A 15-task core multistep set contains 11 two-step and four
three-step edits, including R/S stereochemistry. A separate 15-task
stereochemistry holdout contains 10 exact edits and five fail-closed rejection
tasks across single- and multi-center structures.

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

The benchmark includes paired `freeform`, `checked`, `rdkit_code`, `rdkit_mcp`,
and `molhands` submission adapters for OpenAI-compatible models, with raw-call
telemetry and offline replay:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench model-suite `
  --tasks benchmarks\molhands_bench\data\test_tasks.jsonl `
  --profile-file benchmarks\paratera_model_profiles.json `
  --seeds 0,1,2 `
  --output benchmarks\results\model_suites\my-suite
```

See [the evaluation guide](docs/EVALUATION.md) and
[the real-molecule holdout report](docs/HOLDOUT_REPORT.md) for API
configuration, oracle-isolation rules, and current results. DeepSeek, Qwen,
and GLM use the verified Paratera profiles; GPT uses a separate
`benchmarks/gpt_model_profiles.json` profile resolved from environment
variables. The credential-file convention and frozen Paratera catalog are
documented in [model access](docs/MODEL_ACCESS.md).

## Project documents

- [Public scope and operation maturity](docs/SCOPE.md)
- [Purpose and positioning](docs/PURPOSE.md)
- [Application scenarios](docs/APPLICATION_SCENARIOS.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Operation contract](docs/OPERATIONS.md)
- [Fragment library](docs/FRAGMENT_LIBRARY.md)
- [Installation and backend notes](docs/INSTALLATION.md)
- [Open-source evaluation plan](docs/ACTION_PLAN.md)
- [Paired LLM evaluation](docs/EVALUATION.md)
- [Model access and provider catalog](docs/MODEL_ACCESS.md)
- [Real-molecule holdout report](docs/HOLDOUT_REPORT.md)
- [Ring-fusion holdout report](docs/RING_FUSION_REPORT.md)
- [Core multistep edit set](docs/MULTISTEP_REPORT.md)
- [Tetrahedral stereochemistry holdout](docs/STEREO_REPORT.md)
- [GPT holdout result](docs/GPT_HOLDOUT_REPORT.md)
- [All-feature model coverage matrix](docs/COVERAGE_MATRIX.md)
- [Chinese illustrated release report](reports/MolHands_v0.3.0a1_release_report.pdf)
- [Standalone HTML release report](reports/MolHands_v0.3.0a1_release_report.html)
- [Release report source](reports/MolHands_v0.3.0a1_release_report.md)
- [Archived developer-preview draft](paper/MolHands-short-paper.pdf)
- [Release notes](docs/RELEASE_NOTES_v0.3.0a1.md)
- [Changelog](CHANGELOG.md)
- [Citation metadata](CITATION.cff)
- [Security policy](SECURITY.md)
- [Contributing](CONTRIBUTING.md)
- [Chinese illustrated experiment report](reports/MolHands实验报告_20261203.docx)
- [Substitution-interface calibration](docs/INTERFACE_CALIBRATION.md)
- [Third-party components](docs/THIRD_PARTY.md)
- [Development progress](docs/PROGRESS.md)
- [Archived pilot](docs/archive/AGENT_HALLUCINATION_PILOT.md)

## License

MolHands core code is released under the MIT License. Optional third-party
software and data retain their own licenses. In particular, MOLCANO is installed
from upstream and has inconsistent license metadata; see
[third-party components](docs/THIRD_PARTY.md) before redistribution or
commercial use.

If you use this release in academic work, cite the repository and version using
the metadata in [`CITATION.cff`](CITATION.cff).
