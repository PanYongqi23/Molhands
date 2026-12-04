# Paired LLM molecular-edit evaluation

MolHands includes a reproducible model-backed evaluation for the versioned
development split, a frozen real-molecule holdout, the all-feature matrix, and a
separate 12-task application suite. The primary matrix compares five submission
paths under the same task, model, temperature, token limit, and network retry
policy.

| Arm | What the model may return | Backend construction |
| --- | --- | --- |
| `freeform` | A final SMILES or a model-authored rejection | No |
| `checked` | Final SMILES with validation and parent-copy feedback | No |
| `rdkit_code` | A short RDKit script executed in a restricted subprocess | RDKit script |
| `rdkit_mcp` | Stateful generic RDKit MCP tool calls | RDKit MCP tools |
| `molhands` | One typed MolHands operation and its arguments | Yes |

Temperature is fixed at `0.0`. `checked`, `rdkit_code`, `rdkit_mcp`, and
`molhands` allow at most two semantic corrections. All arms use the same
transport-level retry limit.

## Oracle isolation

The prompt builder receives only:

- the natural-language instruction;
- parent candidate IDs and canonical parent structures;
- graph-derived atom, bond, and fusion-edge IDs;
- templates explicitly named in the instruction;
- the supported operation catalog for the MolHands arm.

The task oracle, expected structures, expected error text, hidden
`operation_arguments`, and stored target are never serialized into model
messages. Regression tests enforce this boundary.

## OpenAI-compatible configuration

The client reads credentials only from process environment variables:

```powershell
$env:MOLHANDS_MODEL_BASE_URL = "https://provider.example/v1"
$env:MOLHANDS_MODEL_API_KEY = "<local secret>"
```

`OPENAI_BASE_URL`, `OPENAI_API_KEY`, and `CODEX_API_KEY` are accepted as
fallbacks. Secrets are not read from tracked project files and are not written
to run artifacts.

The checked-in `benchmarks/paratera_model_profiles.json` contains the endpoint,
model IDs, provider-specific request flags, and prices for the non-secret
Parallel Intelligence Cloud profiles. Set `PARATERA_API_KEY` in the process
environment or the ignored local `.env` before using it. GPT uses the separate
`benchmarks/gpt_model_profiles.json` profile, which resolves `OPENAI_BASE_URL`
and `OPENAI_API_KEY` from the environment without committing either value.

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench model-suite `
  --tasks benchmarks\molhands_bench\data\test_tasks.jsonl `
  --profile-file benchmarks\gpt_model_profiles.json `
  --seeds 0 `
  --arms freeform,checked,rdkit_code,rdkit_mcp,molhands `
  --output benchmarks\results\model_suites\gpt-final
```

The authenticated provider returned 93 model IDs on 2026-12-02. The frozen
catalog and local credential-file convention are documented in
[MODEL_ACCESS.md](MODEL_ACCESS.md); the three primary profiles remain narrowly
selected for comparability. GPT uses the separate profile documented below.

### Wire protocol

The model client supports:

- `chat_completions` for OpenAI-compatible `/chat/completions` endpoints;
- `responses` for Codex/OpenAI-compatible `/responses` endpoints.

Use `--wire-api responses` for the latter. Chat-style messages are mapped to
Responses `input`, output extraction reads message content of type
`output_text`, and response usage is read from
`input_tokens_details`/`output_tokens_details` when present. Provider-specific
settings such as reasoning effort remain in `--extra-body-json` and are recorded
in every new run manifest.

## Complete coverage matrix

`benchmarks/molhands_bench/data/test_coverage_tasks.jsonl` combines the four
frozen hidden sets:

| Family | Tasks |
| --- | ---: |
| Atom, bond, and substructure local edits plus rejection | 28 |
| Template-edge ring fusion | 12 |
| Tetrahedral stereochemistry and rejection | 15 |
| Two- and three-step editing | 15 |
| Total | 70 |

Every previously evaluated model is run across all 70 tasks and all five arms:
DeepSeek-V4.1-Flash, Qwen3.8-Flash, GLM-4-FlashX, GPT-5.5, and
GPT-5.6-Luna. The report generator refuses to emit a matrix if any
model/arm/family cell is missing.

MolHands completed all 12 ring-fusion and all 15 stereochemistry tasks for
every model. All-family MolHands totals are `70/70` for DeepSeek, `70/70` for
Qwen, `60/70` for GLM, `69/70` for GPT-5.5, and `67/70` for GPT-5.6-Luna.
The only all-model task-family losses are in multistep execution.

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench audit-coverage
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench write-coverage-report `
  --run benchmarks\results\model_suites\all_features_all_models_20261203\paratera\DeepSeek-V4_1-Flash\seed-0\results.json `
  --run benchmarks\results\model_suites\all_features_all_models_20261203\paratera\Qwen3_8-Flash\seed-0\results.json `
  --run benchmarks\results\model_suites\all_features_all_models_20261203\paratera\GLM-4-FlashX\seed-0\results.json `
  --run benchmarks\results\model_suites\all_features_all_models_20261203\gpt\gpt-5_6-luna\seed-0\results.json `
  --run benchmarks\results\model_suites\all_features_all_models_20261203\gpt\gpt-5_5\seed-0\results.json `
  --output docs\COVERAGE_MATRIX.md
```

## Application scenario suite

`benchmarks/molhands_bench/data/test_application_tasks.jsonl` is a separate
12-task suite derived from audited frozen tasks:

| Scenario | Tasks | Source |
| --- | ---: | --- |
| P0 materials fused-ring construction | 4 | ring-fusion holdout |
| P1 paper/patent structure audit | 4 | real-molecule local edits and rejection |
| P2 chiral analog safety | 4 | tetrahedral stereochemistry holdout |

Only the application instruction prefix and tags change. Parents, operations,
oracles, correction budget, and scoring remain unchanged. Deterministic
controls score `12/12` for oracle and direct MolHands and `0/12` for unchanged,
shuffled, and invalid structures.

The paired three-arm application result at seed 0 is:

| Model | Free-form | Generic RDKit MCP | MolHands |
| --- | ---: | ---: | ---: |
| GLM-4-FlashX | 1/12 | 3/12 | 12/12 |
| Qwen3.8-Flash | 4/12 | 6/12 | 12/12 |
| GPT-6-Astra | 8/12 | 8/12 | 12/12 |

On the P0 subset, both non-MolHands arms score `0/4` for GLM and Qwen and
`1/4` for GPT-6-Astra; MolHands scores `4/4` for all three. On P1, GPT-6
reaches `4/4` with every arm, showing that local-edit capability substantially
overlaps with a competent generic RDKit tool. On P2, GPT-6 reaches `3/4` with
the two baselines and `4/4` with MolHands. These 12 tasks and one seed are
application evidence, not a ranking. See
[APPLICATION_SCENARIOS.md](APPLICATION_SCENARIOS.md).

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench.application_suite audit
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench run `
  --tasks benchmarks\molhands_bench\data\test_application_tasks.jsonl `
  --output benchmarks\results\application_baselines
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench.application_suite report `
  --run benchmarks\results\model_runs\application_glm_flashx_20261203\results.json `
  --run benchmarks\results\model_runs\application_qwen_flash_20261203\results.json `
  --run benchmarks\results\model_runs\application_gpt6_astra_formal_20261203_responses\results.json `
  --output benchmarks\results\application_comparison_20261203
```

## Commands

Run a five-arm smoke test:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench model-run `
  --model DeepSeek-V4.1-Flash `
  --base-url https://llmapi.paratera.com/v1 `
  --api-key-env PARATERA_API_KEY `
  --extra-body-json '{"thinking":{"type":"disabled"}}' `
  --arms freeform,checked,rdkit_code,rdkit_mcp,molhands `
  --limit 5 `
  --workers 5
```

Run a multi-model, multi-seed holdout suite:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench model-suite `
  --tasks benchmarks\molhands_bench\data\test_tasks.jsonl `
  --profile-file benchmarks\paratera_model_profiles.json `
  --seeds 0,1,2 `
  --arms freeform,checked,rdkit_code,rdkit_mcp,molhands `
  --workers 6 `
  --output benchmarks\results\model_suites\my-suite
```

Use `--reuse-existing` to resume only missing model/seed combinations. Reuse is
allowed only when the model, seed, arms, task count, and canonical task-set hash
match.

Re-score saved submissions without making API calls:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench replay `
  --input benchmarks\results\model_runs\<run>\results.json `
  --output benchmarks\results\model_runs\<run>-replay
```

## Run artifacts

Each run records:

- the model, prompt version, temperature, seed, and token limit;
- the task-set SHA-256;
- full request messages and raw model responses;
- token usage, latency, finish reason, and optional estimated cash cost;
- typed MolHands tool traces, candidate IDs, and actionable backend errors;
- the submitted outcome and independent oracle evaluation.

The main files are `results.json`, `model_calls.jsonl`, `manifest.json`, and
`REPORT.md`. New manifests record the wire protocol and provider-specific
extra request body. Replay reads the saved submission and does not need an API
key.

## Primary local-edit holdout result

The final holdout contains 28 tasks built from 14 real molecules across
non-fullerene acceptors, TADF emitters, electrolyte solvents, natural products,
sugars, lipids, and small peptides. It was frozen before the primary evaluation
and is separate from the calibration set used to debug scoring. It contains
atom, bond, and substructure edits plus safe rejection; it does not contain
fused-ring construction.

The primary population is DeepSeek-V4.1-Flash, Qwen3.8-Flash, and
GLM-4-FlashX with seeds 0, 1, and 2. Each arm therefore contains 84 task
evaluations per model.

| Model | Best non-MolHands baseline | MolHands | Interpretation |
| --- | ---: | ---: | --- |
| DeepSeek | RDKit MCP 81/84 | 81/84 | tie with generic MCP |
| Qwen | RDKit MCP 84/84 | 79/84 | generic MCP stronger |
| GLM | RDKit MCP 69/84 | 78/84 | MolHands stronger |

MolHands substantially outperforms free-form SMILES and RDKit code generation
for all three models. The current experiment does not establish a consistent
advantage over a competent generic RDKit MCP surface. See
[the complete holdout report](HOLDOUT_REPORT.md) and the generated
[suite summary](../benchmarks/results/model_suites/final_holdout_multiseed_20261202/SUMMARY.md).
That local-edit table was recorded before `rdkit_apply_smiles` was added; the
current generic control has an additional model-authored SMILES path. The
ring-fusion suite below was run with the current comparable surface.

The GPT supplementary population uses the same frozen tasks but one seed:

| Model | Freeform | Checked | RDKit code | Generic MCP | MolHands |
| --- | ---: | ---: | ---: | ---: | ---: |
| GPT-5.6-Luna | 24/28 | 25/28 | 22/28 | 28/28 | 28/28 |

See [the GPT holdout report](GPT_HOLDOUT_REPORT.md). It is not combined with
the three-seed Paratera estimates.

The `rdkit_mcp` arm is not a full MolHands alternative: it exposes only
registered-SMILES mutation, replacement, and model-authored full-SMILES
submission, without candidate lineage, provenance, batches, templates, or
dedicated fused-ring operations. It is also not a universal definition of every
third-party RDKit MCP server. Its local operations deliberately call the same
RDKit chemistry helpers used by MolHands, keeping the chemistry implementation
constant while removing the MolHands contract. The benchmark therefore
compares two overlapping local-edit surfaces; the result must not be read as
an overall ranking of the products.

## Supplementary development-split result

A single-seed run over all 58 development tasks adds fused-ring construction
and bounded fused-core search. It is diagnostic data, not a held-out claim.

| Model | MolHands | RDKit MCP | RDKit code | Freeform |
| --- | ---: | ---: | ---: | ---: |
| DeepSeek | 58/58 | 36/58 | 38/58 | 20/58 |
| Qwen | 56/58 | 36/58 | 36/58 | 27/58 |
| GLM | 45/58 | 36/58 | 5/58 | 12/58 |

MolHands completed every fused-ring task under DeepSeek and Qwen, and 11/12
under GLM. The generic MCP baseline intentionally exposes only local atom, bond,
and substructure tools, so its zero fused-ring score describes a missing
capability rather than a failed attempt. RDKit code is the capability-comparable
baseline and scored 5/12, 4/12, and 0/12 on explicit fusion; MolHands scored
12/12, 12/12, and 11/12.

This development evidence motivated the separate frozen ring-fusion holdout
reported below; it is not itself a held-out result. Qwen's two MolHands
failures in this run were
rejection-message mismatches. GLM's remaining losses were concentrated in
fused-core search, rejection, and invalid model-selected operations.

## Frozen ring-fusion holdout

A separate 12-task ring-fusion holdout now covers 7 C-C, 3 C-N, and 2 N-N
fusion edges across single-ring parents and fused seeds. The generic MCP arm
includes `rdkit_apply_smiles`, so models can submit a complete SMILES through
MCP. Its failures therefore measure invalid or semantically wrong structure
edits rather than a missing fusion tool.

| Model | Freeform | Checked | RDKit code | Generic MCP | MolHands |
| --- | ---: | ---: | ---: | ---: | ---: |
| DeepSeek | 0/36 | 0/36 | 8/36 | 0/36 | 36/36 |
| Qwen | 0/36 | 0/36 | 1/36 | 0/36 | 36/36 |
| GLM | 0/36 | 0/36 | 0/36 | 0/36 | 36/36 |

Each cell pools seeds 0, 1, and 2. MolHands completed all 108 fused-ring
evaluations; 34 of 36 generic-MCP DeepSeek failures were valid but incorrect
structures. See [the ring-fusion report](RING_FUSION_REPORT.md).

## Core multistep set

The 15-task core multistep set contains 11 two-step and four three-step
trajectories. It covers atom mutation, substructure replacement, R/S inversion,
R/S assignment, and stereocenter clearing without requiring optional backends.
The direct-operation baseline executes every recorded step through the public
candidate API and scores `15/15`; parent and shuffled controls score `0/15`.

The MolHands model adapter performs one operation per model call. After each
successful action it refreshes the current candidate inspection and sends the
model the completed action history and remaining step count. Other arms receive
the complete multistep instruction and return a final structure in one
submission.

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench audit-multistep
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench run `
  --tasks benchmarks\molhands_bench\data\test_multistep_tasks.jsonl `
  --baselines parent,oracle,shuffled,invalid,molhands_direct
```

See [the core multistep report](MULTISTEP_REPORT.md).

## Earlier development result

The completed model-evaluation checkpoint is commit `56e671f` on the
`PanYongqi23/Molhands` repository. The local regression suite accompanying this
run reports `42 passed`, and `ruff` is clean.

The checked-in `gpt-5.6-luna_20261202_full_v1.2` run uses prompt version
`molhands-edit-model-v1.2`, seed `0`, temperature `0.0`, and all 58 development
tasks. See its
[generated report](../benchmarks/results/model_runs/gpt-5.6-luna_20261202_full_v1.2/REPORT.md)
and
[offline replay](../benchmarks/results/model_runs/gpt-5.6-luna_20261202_full_v1.2_replay/REPORT.md).

| Arm | Semantic success | Valid but wrong | Invalid | Rejection error |
| --- | ---: | ---: | ---: | ---: |
| `freeform` | 40/58 (69.0%) | 7 | 1 | 10 |
| `checked` | 41/58 (70.7%) | 7 | 0 | 10 |
| `molhands` | 58/58 (100%) | 0 | 0 | 0 |

Fused-ring results:

| Arm | Fused-ring success | Fused-core search success |
| --- | ---: | ---: |
| `freeform` | 6/12 | 5/6 |
| `checked` | 6/12 | 5/6 |
| `molhands` | 12/12 | 6/6 |

The run made 190 model calls and used 277,600 reported tokens. The endpoint did
not provide a per-token cash price, so monetary cost is recorded as unavailable
instead of being estimated from an unrelated provider.

An earlier v1.1 full run scored `56/58` for MolHands. Its two failures came from
the model adding an invalid optional `max_attempts` argument. Prompt v1.2
requires unspecified optional arguments to use backend defaults and resolves
both failures. The
[diagnostic run](../benchmarks/results/model_runs/gpt-5.6-luna_20261202_full/REPORT.md)
is retained.

## Interpretation limits

- The primary holdout has 28 tasks and three seeds; repeated tasks are not
  independent observations across seeds.
- Temperature zero does not guarantee deterministic provider output.
- The primary holdout covers local atom, bond, and substructure edits plus safe
  rejection. It does not cover fused-ring construction or CReM fragment
  operations.
- The separate core multistep set covers two or three RDKit-core operations,
  not branching plans, CReM growth/linking, or fused-ring multistep work.
- The separate ring-fusion holdout covers explicit template-edge fusion, not
  arbitrary bridgehead fusion or every possible fused topology.
- Oracle exactness is suitable for deterministic edit fidelity, not creative
  molecule design or synthesizability.
- The result measures instruction-to-structure fidelity, validity, rejection,
  and tool recovery; it does not measure synthesis feasibility or molecular
  property quality.

## Project status

The benchmark now has frozen local-edit, ring-fusion, and core multistep
holdouts, multi-model and multi-seed results, a comparable generic MCP
SMILES-submission path, a separate GPT profile/result, and a post-fix Qwen
calibration result. It also has a frozen 12-task application suite, a
three-model application comparison, a Responses-protocol client, and a
publishable HTML/SVG/PNG showcase. The next evaluation cycle should add CReM
and broader fusion-topology coverage. See
[PROGRESS.md](PROGRESS.md) for the broader project handoff.
