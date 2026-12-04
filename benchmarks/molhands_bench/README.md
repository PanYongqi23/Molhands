# MolHands molecular edit benchmark

This package replaces the original five-task pilot with a versioned development
split and executable scoring flow for molecular structure edits.

## Current split

`data/dev_tasks.jsonl` contains 58 generated development tasks:

| Family | Tasks |
| --- | ---: |
| Atom edit | 10 |
| Bond edit | 10 |
| Substructure replacement | 10 |
| Fused-ring construction | 12 |
| Bounded fused-core search | 6 |
| Safe rejection | 10 |

The fused-ring tasks require the optional MOLCANO backend when they are
generated or executed through `molhands_direct`. Loading and scoring the checked
in task file only requires RDKit.

`data/test_tasks.jsonl` is the frozen real-molecule local-edit holdout. It
contains 28 atom, bond, substructure-replacement, and safe-rejection tasks
across non-fullerene acceptors, TADF emitters, electrolyte solvents, natural
products, sugars, lipids, and small peptides. The source molecules are recorded
with PubChem CIDs. `data/test_tasks.lock.json` pins the file hash.

`data/test_ring_fusion_tasks.jsonl` is the separate frozen ring-fusion holdout.
It contains 12 `fuse_candidate_with_template` tasks covering 7 C-C, 3 C-N, and
2 N-N fusion edges across single-ring parents and fused seeds. The generic MCP
control can submit model-authored complete SMILES through `rdkit_apply_smiles`,
so it is capability-comparable on this task family.

`data/test_multistep_tasks.jsonl` is a 15-task RDKit-only multistep set. It
contains 11 two-step and four three-step trajectories across atom mutation,
substructure replacement, and tetrahedral stereochemistry. Each later step must
reuse the candidate ID returned by the previous step. `molhands_direct`
executes the recorded sequence; the model adapter exposes one action at a time
and refreshes the candidate context between actions.

`data/test_stereo_tasks.jsonl` is a 15-task tetrahedral stereochemistry holdout.
It contains 10 exact R/S edit tasks and five fail-closed rejection tasks,
covering assignment, inversion, clearing, single-center molecules, sugars, and
natural products.

`data/test_coverage_tasks.jsonl` combines all four hidden sets into a 70-task
coverage matrix. `test_coverage_tasks.lock.json` pins both the file hash and the
canonical model-evaluation task-set hash.

`data/test_application_tasks.jsonl` is a separately frozen 12-task
application-context suite:

| Scenario | Tasks | Source task family |
| --- | ---: | --- |
| P0 materials fused-ring construction | 4 | ring fusion |
| P1 paper/patent structure audit | 4 | atom, replacement, rejection |
| P2 chiral analog safety | 4 | tetrahedral stereochemistry |

The suite only adds an application instruction prefix and tags. Parent
structures, operations, and oracles are inherited from audited source splits.
It is intended for the paired `freeform`, `rdkit_mcp`, and `molhands`
comparison used by the public application showcase. See
[`APPLICATION_SCENARIOS.md`](../../docs/APPLICATION_SCENARIOS.md).

Generate and freeze a replacement holdout only when intentionally starting a
new evaluation cycle:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench generate-test --force
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench audit
```

Generate or audit the ring-fusion holdout:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench generate-fusion-test --force
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench audit-fusion
```

Generate or audit the multistep set:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench generate-multistep --force
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench audit-multistep
```

Generate or audit the stereochemistry set:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench generate-stereo-test --force
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench audit-stereo
```

Generate or audit the unified all-feature matrix:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench generate-coverage --force
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench audit-coverage
```

Generate or audit the application-context suite:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench.application_suite generate --force
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench.application_suite audit
```

## Task schema

Every task uses `molhands-edit-task.v1` and records:

- task ID, family, difficulty, and split;
- natural-language instruction;
- one or more parent SMILES;
- the intended MolHands operation and arguments;
- optional ordered steps for multistep trajectories;
- an exact, allowed-set, or rejection oracle;
- tags and a generator source identifier.

Structure tasks contain canonical expected outputs. Rejection tasks record the
expected error type and required error-message fragments.

## Commands

Generate the development split:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench generate
```

Run deterministic baselines:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench run
```

Run selected baselines:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench run `
  --baselines parent,oracle,invalid,molhands_direct
```

The runner writes `results.json` and `REPORT.md` under
`benchmarks/results/dev_baselines` by default.

Run the paired model evaluation:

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

Omit `--limit` for the full 58-task split. The client requires an
OpenAI-compatible endpoint and API key through environment variables. See
[the evaluation guide](../../docs/EVALUATION.md) for configuration and artifact
details. The verified Paratera endpoint, ignored local credential convention,
and frozen 93-model catalog are listed in
[model access](../../docs/MODEL_ACCESS.md).

Replay saved model submissions without an API call:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench replay `
  --input benchmarks\results\model_runs\<run>\results.json `
  --output benchmarks\results\model_runs\<run>-replay
```

Run a multi-model suite with a non-secret profile file:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench model-suite `
  --tasks benchmarks\molhands_bench\data\test_tasks.jsonl `
  --profile-file benchmarks\paratera_model_profiles.json `
  --seeds 0,1,2 `
  --output benchmarks\results\model_suites\my-suite
```

The GPT profile resolves its provider endpoint and credential from
`OPENAI_BASE_URL` and `OPENAI_API_KEY`:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench model-suite `
  --tasks benchmarks\molhands_bench\data\test_tasks.jsonl `
  --profile-file benchmarks\gpt_model_profiles.json `
  --seeds 0 `
  --arms freeform,checked,rdkit_code,rdkit_mcp,molhands `
  --output benchmarks\results\model_suites\gpt-final
```

## Baseline meaning

| Baseline | Purpose |
| --- | --- |
| `parent` | Negative control that returns the unchanged parent |
| `oracle` | Validates that each task accepts its recorded target |
| `shuffled` | Negative control that returns another task's target |
| `invalid` | Negative control that returns an unparsable structure |
| `molhands_direct` | Executes the recorded operation through MolHands |

The positive baselines validate task executability and oracle behavior. The
negative baselines verify that valid but unrelated structures are not accepted.
These are not LLM comparisons.

## Current validation result

The checked-in development run reports:

| Baseline | Semantic success |
| --- | ---: |
| `parent` | 0/58 |
| `oracle` | 58/58 |
| `shuffled` | 0/58 |
| `invalid` | 0/58 |
| `molhands_direct` | 58/58 |

See [the generated report](../results/dev_baselines/REPORT.md).

## Model-backed results

The prompt-v1.2 run with `gpt-5.6-luna` scored:

| Arm | Semantic success | Valid but wrong | Invalid | Rejection error |
| --- | ---: | ---: | ---: | ---: |
| `freeform` | 40/58 | 7 | 1 | 10 |
| `checked` | 41/58 | 7 | 0 | 10 |
| `molhands` | 58/58 | 0 | 0 | 0 |

This earlier result is retained as a development-split diagnostic. The primary
current result uses the frozen real-molecule holdout with
DeepSeek-V4.1-Flash, Qwen3.8-Flash, and GLM-4-FlashX over seeds 0, 1, and 2.
MolHands substantially outperforms free-form SMILES and RDKit code generation,
but ties or trails the generic RDKit MCP arm depending on the model. See
[`HOLDOUT_REPORT.md`](../../docs/HOLDOUT_REPORT.md) for the complete result and
interpretation. Raw prompts, responses, tool traces, token usage, and
replayable submissions are stored under
[`results/model_suites`](../results/model_suites).

On the separate 12-task ring-fusion holdout, MolHands scored 36/36 for each of
DeepSeek, Qwen, and GLM across three seeds. The generic MCP control scored
0/36 for each model after being given `rdkit_apply_smiles`; its failures were
valid-but-wrong or invalid model-authored structures, not a missing tool.
See [`RING_FUSION_REPORT.md`](../../docs/RING_FUSION_REPORT.md).
