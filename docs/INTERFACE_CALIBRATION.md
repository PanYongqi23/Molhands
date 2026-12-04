# Substitution-interface diagnosis and calibration

Date: 2026-12-02

## Observed MolHands failures

On the 28-task local-edit holdout, Qwen had five failing evaluations over three
seeds. Every failing evaluation occurred in `replace_substructure`:

| Observed replacement attempt | Count | Result |
| --- | ---: | --- |
| `new_fragment_smiles="[N]"` | 3 | radical nitrogen; all candidates rejected |
| `new_fragment_smiles="[NH]"` | 2 | radical nitrogen; all candidates rejected |
| `new_fragment_smiles="[F-]"` | 1 attempt | invalid replacement; the correction loop then used `mutate_atom` successfully |

The failures are argument-construction failures, not operation-selection
failures. Qwen treated bracket notation from a SMARTS query or an element name
as interchangeable with neutral SMILES. In SMILES, `N` has implicit hydrogens
appropriate to its environment, while `[N]` is an explicitly specified neutral
nitrogen with no implicit hydrogens and an unpaired electron. `[NH]` likewise
does not mean the neutral amine needed by the task.

The old tool error was
`backend output contained no new, valid, non-duplicate candidate`. It did not
say that generated structures had been rejected for unpaired electrons, so the
model had no useful evidence with which to correct the fragment.

Related failures in other models were different:

- DeepSeek set `replace_all=true` on all three NFA replacement evaluations,
  despite the instruction asking for one matching site.
- GLM set `replace_all=true` on all six of its TADF and natural-product
  replacement evaluations, also changing more sites than requested.

## Interface repair in prompt v1.4

- `new_fragment_smiles` is described as a complete connected replacement
  fragment, with explicit examples showing that neutral elements use
  unbracketed symbols and `[N]` is a radical.
- `old_smarts` must be copied from the instruction.
- `replace_all` is documented as defaulting to false and as replacing every
  match only when explicitly requested.
- `limit` is documented as a result cap, not a site selector.
- If all generated replacement structures fail MolHands validation, the error
  now includes the exact `new_fragment_smiles` value and the validation reason.
  For an unpaired-electron failure it recommends `N` instead of `[N]` and
  explains when an explicit `[NH2]` fragment is appropriate.

## Calibration evidence

The calibration file predates and is separate from the final local-edit split.
It also contains 28 tasks built from 14 source molecules, but a different
molecule set: 19 task IDs overlap between the two files, while none has the
same parent, instruction, operation arguments, or oracle.

| Check | Result |
| --- | ---: |
| Calibration oracle baseline | 28/28 |
| Calibration direct MolHands baseline | 28/28 |
| Calibration parent negative control | 0/28 |
| Qwen-style bad-fragment then feedback correction, seven replacement tasks | 7/7 |
| Remote Qwen3.8-Flash MolHands calibration run, prompt v1.4 | 28/28 |
| Remote `gpt-5.6-luna` MolHands calibration run | 28/28 |

The seven simulated replacement recoveries each made an invalid first attempt,
received the new validation reason, changed the fragment from bracket/radical
notation to a neutral element, and then produced a scored target.

Artifacts:

- `benchmarks/results/diagnostics/interface_calibration_baselines_20261202`
- `benchmarks/results/diagnostics/interface_calibration_qwen_v1.4_20261202`
- `benchmarks/results/diagnostics/interface_calibration_gpt-5_6-luna_20261202`

## Post-fix Qwen result

The real Qwen run used one seed and the MolHands arm on all 28 independent
calibration tasks. It scored 28/28 with no invalid or valid-but-wrong
replacement. All seven replacement calls used ordinary element symbols and
`replace_all=false` on the first attempt:

```text
Cl  [F]
F   [C]#N
Cl  [F]
N   [OX2H1]
F   [OX2H1]
N   [OX2H1]
O   [SH]
```

This resolves the earlier bracketed-radical failure mode for the evaluated
Qwen tasks. The remaining limitation is generalizability beyond this
calibration set and model seed, not API availability.

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench model-run `
  --tasks benchmarks\molhands_bench\data\calibration_real_molecules_20261202.jsonl `
  --model Qwen3.8-Flash `
  --base-url https://llmapi.paratera.com/v1 `
  --api-key-env PARATERA_API_KEY `
  --extra-body-json '{"enable_thinking":false}' `
  --arms molhands `
  --workers 6 `
  --output benchmarks\results\diagnostics\interface_calibration_qwen_v1.4_20261202
```
