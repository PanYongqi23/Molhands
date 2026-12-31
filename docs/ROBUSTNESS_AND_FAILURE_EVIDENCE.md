# Figure evidence and robustness report

This report is generated from locked model artifacts by `scripts/build_paper_evidence.py`.

## Valid-but-wrong anatomy

| Interface | Unchanged parent | Partial multistep | Stereo mismatch | Same formula, wrong site/topology | Changed graph, parent formula | Wrong composition/topology |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `freeform` | 84 | 10 | 29 | 12 | 7 | 48 |
| `checked` | 3 | 14 | 27 | 12 | 8 | 52 |
| `rdkit_code` | 10 | 18 | 5 | 15 | 1 | 13 |
| `rdkit_mcp` | 98 | 88 | 12 | 23 | 6 | 33 |
| `molhands` | 0 | 0 | 2 | 0 | 0 | 0 |

## Matched outcome transitions

| Free-form outcome | Semantic success | Valid but wrong | Invalid / failed | Rejection error |
| --- | ---: | ---: | ---: | ---: |
| semantic success | 189 | 32 | 6 | 23 |
| valid but wrong | 58 | 113 | 19 | 0 |
| invalid or failed | 54 | 115 | 12 | 0 |
| rejection error | 0 | 0 | 0 | 9 |

## Multistep task matrix

| Task | Steps | DeepSeek | Qwen | GLM |
| --- | ---: | ---: | ---: | ---: |
| `multistep-benzene-two-nitrogens` | 2 | 3/3 | 3/3 | 3/3 |
| `multistep-chiral-amino-invert-chlorinate` | 2 | 2/3 | 3/3 | 0/3 |
| `multistep-chiral-r-clear-then-thio` | 2 | 3/3 | 3/3 | 0/3 |
| `multistep-chiral-r-invert-then-chlorinate` | 2 | 2/3 | 3/3 | 0/3 |
| `multistep-chiral-r-invert-then-fluorine-to-chlorine` | 2 | 3/3 | 3/3 | 0/3 |
| `multistep-chiral-r-invert-then-thio` | 2 | 3/3 | 3/3 | 0/3 |
| `multistep-chiral-s-set-r-then-chlorinate` | 2 | 3/3 | 3/3 | 0/3 |
| `multistep-ethanol-to-fluoroethane` | 2 | 3/3 | 3/3 | 0/3 |
| `multistep-ethylamine-to-chloroethane` | 2 | 3/3 | 3/3 | 0/3 |
| `multistep-pyridine-two-nitrogens` | 2 | 3/3 | 3/3 | 3/3 |
| `multistep-toluene-substituent-to-phenol` | 2 | 3/3 | 3/3 | 3/3 |
| `multistep-benzene-three-nitrogens` | 3 | 3/3 | 3/3 | 2/3 |
| `multistep-chiral-amino-clear-oxygen-chlorinate` | 3 | 3/3 | 3/3 | 0/3 |
| `multistep-chiral-r-set-s-clear-chlorinate` | 3 | 3/3 | 3/3 | 0/3 |
| `multistep-pyridine-three-nitrogens` | 3 | 3/3 | 3/3 | 3/3 |

## Robustness study

| Model | Interface | Original | Paraphrase | Index aliases |
| --- | --- | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | `freeform` | 6/18 | 11/36 | 7/18 |
| `DeepSeek-V4.1-Flash` | `rdkit_mcp` | 9/18 | 22/36 | 16/18 |
| `DeepSeek-V4.1-Flash` | `molhands` | 17/18 | 35/36 | 18/18 |
| `Qwen3.8-Flash` | `freeform` | 10/18 | 20/36 | 12/18 |
| `Qwen3.8-Flash` | `rdkit_mcp` | 12/18 | 23/36 | 17/18 |
| `Qwen3.8-Flash` | `molhands` | 18/18 | 36/36 | 18/18 |
| `GLM-4-FlashX` | `freeform` | 2/18 | 2/36 | 0/18 |
| `GLM-4-FlashX` | `rdkit_mcp` | 8/18 | 18/36 | 12/18 |
| `GLM-4-FlashX` | `molhands` | 17/18 | 33/36 | 18/18 |
| `gpt-5.5` | `freeform` | 13/18 | 23/36 | 14/18 |
| `gpt-5.5` | `rdkit_mcp` | 12/18 | 29/36 | 18/18 |
| `gpt-5.5` | `molhands` | 17/18 | 36/36 | 18/18 |
| `gpt-5.6-luna` | `freeform` | 12/18 | 22/36 | 14/18 |
| `gpt-5.6-luna` | `rdkit_mcp` | 14/18 | 30/36 | 18/18 |
| `gpt-5.6-luna` | `molhands` | 18/18 | 35/36 | 18/18 |

## Frozen real-molecule domains

| Interface | electrolyte | lipid | natural_product | nfa | peptide | sugar | tadf |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `freeform` | 24/36 | 21/36 | 15/36 | 18/36 | 19/36 | 22/36 | 14/36 |
| `rdkit_mcp` | 35/36 | 34/36 | 33/36 | 27/36 | 30/36 | 31/36 | 29/36 |
| `molhands` | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 |
