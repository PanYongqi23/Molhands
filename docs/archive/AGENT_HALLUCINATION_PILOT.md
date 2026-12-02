# Archived agent molecular-edit hallucination pilot

> Historical pilot. The current development benchmark is
> `benchmarks/molhands_bench`; this document is retained as an early motivating
> experiment.

Date: 2026-11-25

## Question

Does binding an Agent to MolHands and structural validation reduce molecular
editing hallucinations compared with asking the same Agent for a final SMILES?

## Design

Two real CHANCE model profiles were used:

- `DeepSeek-V4.1-Flash`
- `Qwen3.8-Flash`

Each model received the same five tasks under three submission modes:

1. `freeform`: return a final SMILES and claimed change directly.
2. `checks`: same free-form output, followed by canonicalization,
   single-component validation, parent-copy rejection, and up to two corrective
   turns.
3. `molhands`: no final SMILES is accepted. The model must choose
   `mutate_atom`, `replace_substructure`, or
   `fuse_candidate_with_template`; MolHands constructs and verifies the result.

Tasks cover:

- aromatic C to N atom replacement;
- methyl to chlorine replacement;
- C-C fused benzothiophene;
- C-N fused indolizine;
- non-peripheral N-N fused quinoidal bicyclic core.

The task oracle is independent of the Agent answer. A valid SMILES that describes
a different molecule counts as a failure, not a success.

## Results

Across both models, ten evaluations per arm:

| submission mode | semantic success | valid but wrong | invalid |
| --- | ---: | ---: | ---: |
| free-form SMILES | 6/10 (60%) | 3/10 | 1/10 |
| free-form plus generic checks | 6/10 (60%) | 3/10 | 1/10 |
| MolHands structured operation | 10/10 (100%) | 0/10 | 0/10 |

Per model:

| model | free-form | checks | MolHands |
| --- | ---: | ---: | ---: |
| DeepSeek | 3/5 | 3/5 | 5/5 |
| Qwen | 3/5 | 3/5 | 5/5 |

The easy atom and substituent replacements succeeded in every arm. The gains came
from fused-ring edits:

- free-form and checks produced a different valid bicyclic heteroaromatic for
  the requested C-N fusion;
- free-form/checks failed the non-peripheral quinoidal fusion, including one
  invalid SMILES and several valid-but-wrong aromatic structures;
- MolHands generated `c1ccn2cccc2c1` for the C-N fusion and
  `C1=CN2C=CC=CN2C=C1` for the non-peripheral product.

The MolHands arm also recovered from invalid operation arguments after receiving
the actual backend error.

Estimated API cost for the full pilot: ¥0.039411.

## Interpretation

Validity and duplicate checks alone do not remove semantic hallucination. A
structure can be valid, new, and still implement the wrong edit.

MolHands helps because it removes free-form structure generation from the final
path: the Agent chooses an operation and backend IDs, while chemistry code
constructs the structure. This makes the submitted object mechanically tied to
the requested edit.

## Limits

- This is a five-task pilot, not a substitute for W4 E0-E3 or a property study.
- Temperature is fixed at zero and each model/task/arm is run once.
- The tasks target operation fidelity, not PCE prediction, novelty, or research
  value.
- W4 has not yet been wired to make MolHands candidate IDs mandatory.

## Reproduction

The benchmark and raw outputs are in
[`benchmarks`](../../benchmarks):

```powershell
.\.venv\Scripts\python.exe benchmarks\agent_hallucination.py `
  --chance-root "<path-to-private-research-harness>" `
  --models deepseek,qwen `
  --budget-per-model 0.5
```

The saved run is in
[`benchmarks/results/agent_hallucination_20261125`](../../benchmarks/results/agent_hallucination_20261125).
