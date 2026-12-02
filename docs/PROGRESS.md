# Development progress and handoff

Last updated: 2026-12-02

This is the canonical status page for MolHands. Read it first when taking over
the project.

## Current snapshot

- Repository:
  [PanYongqi23/Molhands](https://github.com/PanYongqi23/Molhands)
- Active branch: `main`
- Release state: `0.2.4` public-preview development checkpoint
- Model-evaluation feature checkpoint: `56e671f`
- Working tree: clean when this document was written
- Validation: `42 passed`; `ruff` clean
- Stable core: RDKit-only installation with optional MCP, CReM, and MOLCANO
  capabilities
- Development benchmark: 58 tasks across six task families
- Model evaluation: paired `freeform`, `checked`, and `molhands` arms
- Current headline result: MolHands `58/58`; freeform `40/58`; checked `41/58`

The repository is ready for continued development and internal evaluation. It
is not yet a tagged stable release and does not yet have a frozen hidden test
set.

## What is complete

### Public installation and scope

- The base package depends only on RDKit and Pydantic.
- CReM is an optional `crem` extra and is imported only when needed.
- MCP is an optional `mcp` extra.
- MOLCANO is installed separately from its upstream checkout.
- Windows bootstrap defaults to the core plus MCP and exposes optional backend
  flags.
- Stable and experimental capabilities are documented in [SCOPE.md](SCOPE.md).
- Installation, optional backends, and verification commands are documented in
  [INSTALLATION.md](INSTALLATION.md).
- License boundaries are documented in [THIRD_PARTY.md](THIRD_PARTY.md).

### Core operations

- Stable RDKit core: validation, candidate registration, atom mutation,
  bond-order mutation, substructure replacement, inspection, comparison,
  template registration/listing, and atomic batch commits.
- Optional CReM backend: fragment mutation, growth, linking, and ring closure.
- Optional MOLCANO backend: decomposition, shared-atom-map fusion, edge-aware
  template fusion, and bounded fused-core search.
- Candidates retain canonical identity, parent lineage, backend, parameters,
  validation evidence, and operation provenance.
- Atom, bond, and fusion-edge IDs are derived from the stored canonical graph.
- Completed batches reject duplicates and cross-batch candidate reuse.

### Examples and regression coverage

Four executable examples cover:

1. stable atom-index editing;
2. multiple fragment candidates;
3. edge-aware fused-ring construction;
4. explicit rejection of an invalid operation.

Each example has a regression test and emits structured JSON. The current
suite reports `42 passed`.

### Development benchmark

`benchmarks/molhands_bench` replaces the archived five-task pilot.

- Schema: `molhands-edit-task.v1`.
- Development split: 58 tasks.
- Families: atom edit, bond edit, substructure replacement, fused-ring
  construction, bounded fused-core search, and safe rejection.
- Independent structure and rejection oracles.
- Positive controls: oracle and direct MolHands operation.
- Negative controls: parent copy, shuffled targets, and invalid structures.

The deterministic run scores `58/58` for both positive baselines and `0/58` for
all negative baselines. These results validate the task file and scoring flow;
they are not model-performance results.

### Model-backed evaluation

- A provider-neutral submission adapter contract separates benchmark logic from
  API-specific clients.
- The first client supports OpenAI-compatible chat-completions endpoints.
- Credentials are read only from environment variables.
- `freeform`, `checked`, and `molhands` receive paired tasks and deterministic
  settings.
- Model messages exclude task oracles, expected structures, and hidden
  operation arguments.
- Run artifacts retain prompts, raw responses, token usage, latency, tool
  traces, candidate IDs, backend errors, and prompt/task hashes.
- Saved submissions can be re-scored without another model call.

| Arm | Semantic success | Valid but wrong | Invalid | Rejection error |
| --- | ---: | ---: | ---: | ---: |
| `freeform` | 40/58 | 7 | 1 | 10 |
| `checked` | 41/58 | 7 | 0 | 10 |
| `molhands` | 58/58 | 0 | 0 | 0 |

The checked-in `gpt-5.6-luna` run used prompt `molhands-edit-model-v1.2`, seed
`0`, and temperature `0.0`. It made 190 model calls and reported 277,600
tokens. The endpoint did not provide a per-token cash quote, so cost is recorded
as unavailable rather than estimated.

See [EVALUATION.md](EVALUATION.md) for methodology, commands, artifacts,
per-family results, replay instructions, and interpretation limits.

## Current limitations

- The public package is not a fully general molecular editor.
- CReM operation output depends on the selected fragment database.
- CReM ring closure requires a v1 database.
- MOLCANO fused-ring operations remain experimental outside tested templates
  and junction cases.
- MOLCANO upstream license metadata still needs review before redistribution or
  commercial use.
- The `chance` profile is a compatibility profile, not the default public
  interface.
- The model result covers one model, one seed, and the 58-task development
  split.
- Temperature zero does not guarantee deterministic provider output.
- The hidden test split, code-generation baseline, and generic chemistry MCP
  baseline are not complete.
- Windows is the primary tested local environment; macOS and full cross-platform
  installation verification remain release work.

## Immediate next steps

1. Expand and freeze the held-out test split before making broader performance
   claims.
2. Run the same paired protocol on additional models and multiple seeds.
3. Add code-generation and generic chemistry-tool baselines.
4. Review the supported chemical boundary, especially stereochemistry, charges,
   and wider fused-ring cases.
5. Finish cross-platform installation checks and GitHub Actions verification.
6. Prepare release metadata: CHANGELOG, citation information, screenshots or
   demo assets, and a version tag.
7. Decide paper scope only after hidden-test and multi-model results are
   available.

## Verify the current state

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check src tests benchmarks examples
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench run
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench replay `
  --input benchmarks\results\model_runs\gpt-5.6-luna_20261202_full_v1.2\results.json `
  --output benchmarks\results\model_runs\current-replay
```

The replay command does not call a model or require an API key.

## Read next

- [Purpose and positioning](PURPOSE.md)
- [Public scope](SCOPE.md)
- [Architecture](ARCHITECTURE.md)
- [Operation contract](OPERATIONS.md)
- [Installation](INSTALLATION.md)
- [Paired model evaluation](EVALUATION.md)
- [Open-source action plan](ACTION_PLAN.md)
