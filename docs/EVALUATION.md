# Paired LLM molecular-edit evaluation

MolHands includes a reproducible model-backed evaluation for the versioned
development split. The evaluation compares three submission paths under the
same task, model, temperature, token limit, and network retry policy.

| Arm | What the model may return | Backend construction |
| --- | --- | --- |
| `freeform` | A final SMILES or a model-authored rejection | No |
| `checked` | Final SMILES with validation and parent-copy feedback | No |
| `molhands` | One typed MolHands operation and its arguments | Yes |

Temperature is fixed at `0.0`. `checked` and `molhands` allow at most two
semantic corrections. All arms use the same transport-level retry limit.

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

## Commands

Run a five-task smoke test:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench model-run `
  --model gpt-5.6-luna `
  --limit 5 `
  --workers 6
```

Run the full development split:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench model-run `
  --model gpt-5.6-luna `
  --workers 6
```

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
`REPORT.md`. Replay reads the saved submission and does not need an API key.

## Development result

The completed model-evaluation checkpoint is commit `56e671f` on the private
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

- This is one model, one seed, and one sample per task.
- Temperature zero does not guarantee deterministic provider output.
- The task split is development data, not a public hidden test set.
- The result measures instruction-to-structure fidelity, validity, rejection,
  and tool recovery; it does not measure synthesis feasibility or molecular
  property quality.

## Project status

The benchmark and this development result are complete enough for internal
review and follow-up model runs. The next evaluation milestone is a frozen
held-out split. Do not describe the current `58/58` MolHands result as a hidden
test, multi-model, or multi-seed result. See [PROGRESS.md](PROGRESS.md) for the
broader project handoff and release status.
