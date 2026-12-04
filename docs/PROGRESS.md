# Development progress and handoff

Last updated: 2026-12-04

This is the canonical status page for MolHands. Read it first when taking over
the project.

## Current snapshot

- Repository:
  [PanYongqi23/Molhands](https://github.com/PanYongqi23/Molhands)
- Active branch: `main`
- Release state: `0.3.0a1` developer-preview release candidate
- Model-evaluation checkpoint before the holdout expansion: `56e671f`
- Working tree: release snapshot being verified
- Validation: `77 passed`; `ruff` clean
- Stable core: RDKit-only installation with optional MCP, CReM, and MOLCANO
  capabilities
- Development benchmark: 58 tasks across six task families
- Frozen real-molecule local-edit holdout: 28 tasks across seven functional
  domains
- Frozen ring-fusion holdout: 12 tasks covering C-C, C-N, and N-N fusion
- Frozen tetrahedral stereochemistry holdout: 10 exact edits plus 5 rejections
- Core multistep set: 15 tasks, including 11 two-step and four three-step edits
- Model evaluation: `freeform`, `checked`, `rdkit_code`, `rdkit_mcp`, and
  `molhands` arms
- Primary population: DeepSeek-V4.1-Flash, Qwen3.8-Flash, GLM-4-FlashX
- Primary result: three models, three seeds, 1,260 task-arm evaluations
- Cross-model coverage: five previously recorded models, seven task families,
  five submission arms, and a frozen 70-task matrix
- Application suite: 12 tasks split evenly across P0 materials, P1 literature
  audit, and P2 chiral analog scenarios
- Application result: GLM, Qwen, and GPT-6-Astra each score `12/12` with
  MolHands; GPT-6-Astra is a one-seed Responses-protocol smoke study
- Publishable showcase: HTML plus SVG/PNG structure figures, a four-figure
  release report, and a cited short-paper draft

The repository is prepared for its first tagged developer preview. The frozen
split is a benchmark holdout, not a public blinded leaderboard.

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
  bond-order mutation, substructure replacement, tetrahedral R/S assignment,
  inversion and clearing, inspection, comparison, template
  registration/listing, and atomic batch commits.
- Optional CReM backend: fragment mutation, growth, linking, and ring closure.
- Optional MOLCANO backend: decomposition, shared-atom-map fusion, edge-aware
  template fusion, and bounded fused-core search.
- Candidates retain canonical identity, parent lineage, backend, parameters,
  validation evidence, and operation provenance.
- Atom, bond, and fusion-edge IDs are derived from the stored canonical graph.
- Completed batches reject duplicates and cross-batch candidate reuse.

### Examples and regression coverage

Five executable examples cover:

1. stable atom-index editing;
2. multiple fragment candidates;
3. edge-aware fused-ring construction;
4. explicit rejection of an invalid operation;
5. chained stereocenter inversion and atom mutation.

The application showcase generator additionally produces a 12-candidate
fused-ring gallery and before/after structures for literature and chiral
workflows.

Each example has a regression test and emits structured JSON. Additional stress
coverage exercises multi-step lineage, CReM growth and linking, fail-closed ring
closure, chiral sugar edits, and charged lipid edits.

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

The frozen real-molecule holdout contains 28 tasks across non-fullerene
acceptors, TADF emitters, electrolyte solvents, natural products, sugars,
lipids, and small peptides. It scores `28/28` for oracle and direct-operation
baselines and `0/28` for parent-copy, shuffled-target, and invalid-structure
controls. Its task-file hash is pinned in `test_tasks.lock.json`.

The separate ring-fusion holdout contains 12 tasks across C-C, C-N, and N-N
edges. It scores `12/12` for oracle and direct-operation baselines. MolHands
scored `36/36` for each primary model over three seeds. The generic MCP control
now accepts model-authored complete SMILES and scored `0/36`, with failures
classified as semantically wrong or invalid rather than missing capability.
See [RING_FUSION_REPORT.md](RING_FUSION_REPORT.md).

The core multistep set contains 15 RDKit-only trajectories: 11 two-step and
four three-step tasks across atom mutation, substitution, and tetrahedral
stereochemistry. Direct execution scores `15/15`; parent and shuffled controls
score `0/15`. The MolHands model adapter executes one action at a time and
refreshes the current candidate between steps. See
[MULTISTEP_REPORT.md](MULTISTEP_REPORT.md).

The tetrahedral stereochemistry holdout contains 15 tasks: 10 exact R/S edits
and five fail-closed rejection cases. Direct execution scores `15/15`; all
three negative controls score `0/15`. See
[STEREO_REPORT.md](STEREO_REPORT.md).

The frozen application suite contains four tasks per scenario. It reuses
audited source parents, operations, and oracles while adding only application
context and tags. Oracle and direct MolHands score `12/12`; unchanged,
shuffled, and invalid controls score `0/12`. See
[APPLICATION_SCENARIOS.md](APPLICATION_SCENARIOS.md).

### Model-backed evaluation

- A provider-neutral submission adapter contract separates benchmark logic from
  API-specific clients.
- The client supports OpenAI-compatible Chat Completions and Responses wire
  protocols.
- Credentials are loaded from process environment variables or the ignored
  local `.env`/`*_FILE` convention.
- All five arms receive paired tasks and deterministic settings.
- The code arm runs model-authored RDKit in a restricted subprocess with an
  import policy and timeout.
- The `rdkit_mcp` arm uses a stateful generic RDKit MCP tool surface without
  MolHands candidate lineage, provenance, or batch semantics. It can still
  submit model-authored complete SMILES, making it comparable on fusion.
- Model messages exclude task oracles, expected structures, and hidden
  operation arguments.
- Run artifacts retain prompts, raw responses, token usage, latency, tool
  traces, candidate IDs, backend errors, and prompt/task hashes.
- Saved submissions can be re-scored without another model call.

On the frozen holdout, MolHands outperforms free-form SMILES and RDKit code
generation for all three primary models. The result against generic RDKit MCP
is mixed:

| Model | MolHands | RDKit MCP | Freeform | RDKit code |
| --- | ---: | ---: | ---: | ---: |
| DeepSeek | 81/84 | 81/84 | 32/84 | 58/84 |
| Qwen | 79/84 | 84/84 | 47/84 | 55/84 |
| GLM | 78/84 | 69/84 | 3/84 | 6/84 |
| GPT (seed 0) | 28/28 | 28/28 | 24/28 | 22/28 |

The suite recorded about 3.42 million tokens and approximately ¥2.44 at the
captured provider prices. The current evidence does not establish a consistent
advantage over a competent generic RDKit tool surface. See
[HOLDOUT_REPORT.md](HOLDOUT_REPORT.md).

The frozen ring-fusion holdout is the primary fused-ring result. MolHands scored
108/108 pooled evaluations over three models and three seeds. The strongest
non-MolHands result was DeepSeek RDKit code at 8/36.

GPT uses a separate environment-resolved profile. On the same 28-task
local-edit holdout for seed 0, MolHands and generic RDKit MCP both scored
`28/28`; freeform scored `24/28`, checked `25/28`, and RDKit code `22/28`.
See [GPT_HOLDOUT_REPORT.md](GPT_HOLDOUT_REPORT.md).

The all-feature matrix combines local edits, ring fusion, stereochemistry, and
multistep tasks into 70 tasks and runs all five recorded models through all
five arms. See [COVERAGE_MATRIX.md](COVERAGE_MATRIX.md); a model or task-family
cell must not be inferred from the local-edit-only report.

MolHands all-feature scores are `70/70` for DeepSeek, `70/70` for Qwen,
`60/70` for GLM, `69/70` for GPT-5.5, and `67/70` for GPT-5.6-Luna.
All five models complete `12/12` ring-fusion and `15/15` stereochemistry tasks.
Their differences are concentrated in multistep execution.

The separate application comparison evaluates 12 tasks through only three
arms: free-form SMILES, generic RDKit MCP, and MolHands. GLM, Qwen, and
GPT-6-Astra all score `12/12` with MolHands. On P0 fused-ring construction,
MolHands is `4/4` for each model while the non-MolHands arms are `0/4` for GLM
and Qwen and `1/4` for GPT-6-Astra. On P1 the GPT-6 arms tie at `4/4`.
GPT-6-Astra uses the Responses wire API, low reasoning, seed 0, and one sample;
the application study is therefore presentation evidence rather than a
multi-seed ranking.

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
- Repeated tasks across seeds are not independent observations.
- Temperature zero does not guarantee deterministic provider output.
- Tetrahedral R/S editing is stable. Double-bond E/Z, axial, and helical
  stereochemistry remain outside the current scope.
- The local-edit holdout covers atom, bond, and replacement edits plus safe
  rejection. The ring-fusion holdout covers explicit template-edge fusion.
  The core multistep set covers only two or three RDKit-core operations.
- CReM operations and MOLCANO multistep planning remain outside the frozen sets.
- MolHands does not show a consistent advantage over generic RDKit MCP on local
  edits; the surfaces substantially overlap there. The all-feature matrix does
  show a consistent advantage on ring fusion across all five models.
- The application study has only 12 derived tasks and a single seed. It shows
  useful scenario-level direction, not statistical superiority on each family.
- Material candidates prove structure construction and provenance only; they do
  not prove device performance, downstream utility, or experimental
  synthesizability.
- Prompt v1.5 retains the v1.4 bracketed-radical repair and adds stereochemical
  actions plus sequential multistep execution. Qwen scored
  `28/28` on the independent substitution calibration set.
- Windows is the primary tested local environment; macOS and full cross-platform
  installation verification remain release work.

## Immediate next steps

1. Add CReM holdouts without changing the current frozen splits.
2. Expand ring-fusion coverage to additional topologies and document unsupported
   bridgehead cases.
3. Finish tagged GitHub Actions verification and clean package installation.
4. Validate the `v0.3.0a1` release artifacts and publish the preview.
5. Collect external installation feedback before deciding the full-paper scope.

## Verify the current state

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check src tests benchmarks examples
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench run
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench audit
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench audit-fusion
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench audit-multistep
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench audit-stereo
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench audit-coverage
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench.application_suite audit
.\.venv\Scripts\python.exe examples\applications\run_scenario_showcase.py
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
- [Model access and provider catalog](MODEL_ACCESS.md)
- [Real-molecule holdout report](HOLDOUT_REPORT.md)
- [Ring-fusion holdout report](RING_FUSION_REPORT.md)
- [Stereochemistry holdout report](STEREO_REPORT.md)
- [Core multistep edit set](MULTISTEP_REPORT.md)
- [GPT holdout result](GPT_HOLDOUT_REPORT.md)
- [Application scenarios](APPLICATION_SCENARIOS.md)
- [Substitution-interface calibration](INTERFACE_CALIBRATION.md)
- [Open-source action plan](ACTION_PLAN.md)
