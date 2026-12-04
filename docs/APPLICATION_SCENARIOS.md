# Application scenarios

Date: 2026-12-03

MolHands is easiest to understand through three concrete application contexts:

| Scenario | User intent | What MolHands contributes |
| --- | --- | --- |
| P0 materials | Extend a known aromatic core into fused-ring analog candidates | Template-edge construction, validity checks, deduplication, candidate IDs, provenance, atomic batch |
| P1 literature audit | Turn a paper or patent edit claim into the claimed structure | Typed edits, actual atom/bond diff, exact structure oracle, fail-closed rejection |
| P2 chiral analog | Assign, invert, clear, or audit R/S stereochemistry | CIP-aware operations and independent stereochemical scoring |

The generated showcase is in
[`assets/application_scenarios/index.html`](assets/application_scenarios/index.html).
It contains a 12-candidate fused-ring gallery, before/after structures for
paper-style edits, and chiral edit examples.

![MolHands fused-ring candidate showcase](assets/application_scenarios/p0_materials_candidates.svg)

![Paired application benchmark](assets/application_scenarios/application_comparison.svg)

These are **structure-operation** demonstrations. They do not establish
optoelectronic performance, binding affinity, experimental synthesizability, or
the merit of an individual molecule. Downstream property models, simulations,
or DFT may consume the verified candidates.

## Why compare tools

The same model can be asked to perform the same edit through three interfaces:

1. `freeform`: the model writes the final SMILES directly;
2. `rdkit_mcp`: a conventional stateful RDKit MCP surface validates model-authored
   structures and exposes local atom, bond, and replacement tools;
3. `molhands`: the model selects a typed operation, and MolHands constructs the
   candidate.

The application context changes, but the underlying parent structures,
operations, oracles, model prompt policy, temperature, correction budget, and
scoring code are shared.

## Frozen 12-task application suite

The suite has four tasks per scenario:

- P0: carbazole-benzene, dibenzothiophene-thiophene,
  anthracene-pyrrole, and triazine-imidazole fusions;
- P1: TADF atom edit, electrolyte replacement, sugar replacement, and one
  invalid atom-index rejection;
- P2: unassigned-center assignment, D-glucose inversion, quinine clearing, and
  one already-present-R rejection.

The suite reuses independently audited benchmark tasks. Only the application
context and tags are added. Target structures remain hidden from the model
prompt.

Artifacts:

- `benchmarks/molhands_bench/data/test_application_tasks.jsonl`
- `benchmarks/molhands_bench/data/test_application_tasks.lock.json`
- `benchmarks/results/application_baselines_20261203`
- `benchmarks/results/application_comparison_20261203`

Deterministic validation produced:

| Baseline | Result |
| --- | ---: |
| oracle | 12/12 |
| `molhands_direct` | 12/12 |
| unchanged parent | 0/12 |
| shuffled target | 0/12 |
| invalid structure | 0/12 |

## Paired model result

Settings:

- seed 0;
- temperature 0;
- at most two semantic corrections;
- three arms: `freeform`, `rdkit_mcp`, `molhands`;
- GPT-6-Astra uses the Codex Responses wire API and low reasoning effort;
- this is a small application smoke study, not a multi-seed ranking.

### Overall

| Model | Freeform | Generic RDKit MCP | MolHands |
| --- | ---: | ---: | ---: |
| GLM-4-FlashX | 1/12 | 3/12 | 12/12 |
| Qwen3.8-Flash | 4/12 | 6/12 | 12/12 |
| GPT-6-Astra | 8/12 | 8/12 | 12/12 |

### P0 materials fused-ring construction

| Model | Freeform | Generic RDKit MCP | MolHands |
| --- | ---: | ---: | ---: |
| GLM-4-FlashX | 0/4 | 0/4 | 4/4 |
| Qwen3.8-Flash | 0/4 | 0/4 | 4/4 |
| GPT-6-Astra | 1/4 | 1/4 | 4/4 |

This is the clearest application result. Even a strong model writing a complete
SMILES or submitting it through a generic RDKit tool usually misses the exact
edge-aware fused-ring topology.

### P1 literature-style structure audit

| Model | Freeform | Generic RDKit MCP | MolHands |
| --- | ---: | ---: | ---: |
| GLM-4-FlashX | 1/4 | 3/4 | 4/4 |
| Qwen3.8-Flash | 3/4 | 4/4 | 4/4 |
| GPT-6-Astra | 4/4 | 4/4 | 4/4 |

This scenario is deliberately close to ordinary local editing. A strong model
using a competent generic RDKit tool can already do it reliably. MolHands'
additional value here is candidate lineage, actual diffs, and atomic batch
semantics rather than a unique ability to change one atom.

### P2 chiral analog safety

| Model | Freeform | Generic RDKit MCP | MolHands |
| --- | ---: | ---: | ---: |
| GLM-4-FlashX | 0/4 | 0/4 | 4/4 |
| Qwen3.8-Flash | 1/4 | 2/4 | 4/4 |
| GPT-6-Astra | 3/4 | 3/4 | 4/4 |

The remaining failures common to the non-MolHands arms include incorrect
stereochemical interpretation and failure to reject an already-present R
configuration.

## Reproduction

Generate and audit the application suite:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench.application_suite generate --force
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench.application_suite audit
```

Run deterministic controls:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench run `
  --tasks benchmarks\molhands_bench\data\test_application_tasks.jsonl `
  --output benchmarks\results\application_baselines
```

Run a paired model experiment through a Chat Completions-compatible endpoint:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench model-run `
  --tasks benchmarks\molhands_bench\data\test_application_tasks.jsonl `
  --model GLM-4-FlashX `
  --base-url $env:MOLHANDS_MODEL_BASE_URL `
  --api-key-env MOLHANDS_MODEL_API_KEY `
  --arms freeform,rdkit_mcp,molhands `
  --seed 0 `
  --workers 3 `
  --output benchmarks\results\model_runs\application-glm
```

Run GPT-6 through a Codex Responses-compatible endpoint:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench model-run `
  --tasks benchmarks\molhands_bench\data\test_application_tasks.jsonl `
  --model gpt-6-astra `
  --base-url $env:MOLHANDS_RESPONSES_BASE_URL `
  --api-key-env MOLHANDS_MODEL_API_KEY `
  --wire-api responses `
  --extra-body-json '{"reasoning":{"effort":"low"}}' `
  --arms freeform,rdkit_mcp,molhands `
  --seed 0 `
  --workers 3 `
  --output benchmarks\results\model_runs\application-gpt6
```

Generate the consolidated scenario report:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench.application_suite report `
  --run benchmarks\results\model_runs\application-glm\results.json `
  --run benchmarks\results\model_runs\application-gpt6\results.json `
  --output benchmarks\results\application-comparison
```

Generate the HTML and SVG showcase:

```powershell
.\.venv\Scripts\python.exe examples\applications\run_scenario_showcase.py
```
