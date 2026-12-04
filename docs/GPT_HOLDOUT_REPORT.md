# GPT real-molecule holdout result

Date: 2026-12-03

This report covers the 28-task local-edit holdout only. It must not be read as
an all-feature result. Ring fusion, tetrahedral stereochemistry, and multistep
editing are covered by the separate all-feature matrix linked below.

## Protocol

- Model: `gpt-5.6-luna`
- Task file: `benchmarks/molhands_bench/data/test_tasks.jsonl`
- Canonical task-set SHA-256:
  `07c63b56b36136289e21a8d8b61e69f76455199f695915a70a3d203ccf4d7cc8`
- Tasks: 28
- Seed: 0
- Temperature: 0.0
- Arms: freeform, checked, RDKit code, generic RDKit MCP, and MolHands
- Prompt version: `molhands-edit-model-v1.5`
- Model runs: 140

GPT uses `benchmarks/gpt_model_profiles.json`. The profile obtains
`OPENAI_BASE_URL` and `OPENAI_API_KEY` from the environment or ignored local
`.env`; neither provider address nor credential is stored in run artifacts.

The original run was recorded before an optional nonempty `steps` field was
added to the task model. The field is omitted from single-step serialization,
restoring the frozen canonical hash above. Saved GPT submissions were rescored
offline under the current task model without additional model calls.

## Results

| Arm | Semantic success | Rate | Invalid | Rejection mismatch | Tokens |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 24/28 | 85.7% | 2 | 2 | 67,157 |
| checked | 25/28 | 89.3% | 2 | 1 | 71,481 |
| RDKit code | 22/28 | 78.6% | 1 | 5 | 76,281 |
| generic RDKit MCP | 28/28 | 100.0% | 0 | 0 | 87,823 |
| MolHands | 28/28 | 100.0% | 0 | 0 | 99,304 |

MolHands and generic RDKit MCP both complete all 28 local-edit tasks. This
single-seed result therefore does not establish an advantage over a competent
generic RDKit tool surface. GPT does show a clear advantage for typed operation
surfaces over free-form SMILES, checked final SMILES, and model-authored RDKit
code on this set.

MolHands used 35 calls for 28 tasks. Seven tasks required one semantic
correction after a tool-level argument or operation mismatch, and all seven
recovered successfully. The GPT provider did not return a configured cash
price, so cost is reported as unavailable.

## Artifacts

- Original run:
  `benchmarks/results/model_suites/gpt_final_holdout_single_seed_20261203`
- Hash-correct offline replay:
  `benchmarks/results/model_suites/gpt_final_holdout_single_seed_20261203/replay`

## Interpretation limits

- This is one seed, not a three-seed GPT result.
- Repeated task seeds would not be independent observations.
- The holdout covers local atom, bond, replacement, and rejection tasks.
- The generic MCP control calls the same RDKit helper semantics for local edits.
- Fused-ring and multistep GPT results are separate smoke diagnostics, not part
  of this 28-task score.

The complete model-by-feature comparison is
[COVERAGE_MATRIX.md](COVERAGE_MATRIX.md). That matrix includes every previously
evaluated model and must be used for cross-feature conclusions.

## All-feature result

Both GPT models were subsequently evaluated on the unified 70-task matrix:

| Model | Local edits | Ring fusion | Stereo | Multistep | Overall |
| --- | ---: | ---: | ---: | ---: | ---: |
| GPT-5.5 | 28/28 | 12/12 | 15/15 | 14/15 | 69/70 |
| GPT-5.6-Luna | 28/28 | 12/12 | 15/15 | 12/15 | 67/70 |

The earlier local-edit tie with generic MCP does not extend to ring fusion:
GPT-5.5 generic MCP scored `0/12` and GPT-5.6 generic MCP scored `6/12`, while
MolHands scored `12/12` for both. The remaining GPT failures are in the
multistep family.

## GPT-6 application supplement

GPT-6-Astra was subsequently run on the separate 12-task P0–P2 application
suite through the Codex Responses wire protocol. Settings were seed 0,
temperature 0, low reasoning effort, and at most two semantic corrections.

| Arm | Application tasks |
| --- | ---: |
| free-form SMILES | 8/12 |
| generic RDKit MCP | 8/12 |
| MolHands | 12/12 |

The difference is concentrated in P0 fused-ring construction: free-form and
generic MCP scored `1/4`, while MolHands scored `4/4`. On P1 local structure
audit all three arms scored `4/4`. On P2, the two baselines scored `3/4` and
MolHands scored `4/4`.

This is a single-seed application smoke study, not another multi-seed GPT
holdout. See [APPLICATION_SCENARIOS.md](APPLICATION_SCENARIOS.md).
