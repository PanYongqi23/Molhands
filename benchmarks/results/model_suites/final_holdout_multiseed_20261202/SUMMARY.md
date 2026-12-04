# MolHands multi-model holdout suite

Models: `DeepSeek-V4.1-Flash`, `Qwen3.8-Flash`, `GLM-4-FlashX`; seeds: [0, 1, 2]; tasks: 28

Task-set SHA-256: `07c63b56b36136289e21a8d8b61e69f76455199f695915a70a3d203ccf4d7cc8`

## Task coverage

| family | tasks |
| --- | ---: |
| atom_edit | 7 |
| bond_edit | 7 |
| reject | 7 |
| substructure_replace | 7 |

Interpret this suite only over the families listed above. A local-edit split is not an overall capability ranking against a chemistry MCP surface that may expose different operations.

## Overall

| model | arm | pooled success | seed mean | seed stdev | valid but wrong | invalid | rejection errors | calls | tokens | cost |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | freeform | 32/84 (38.1%) | 38.1% | 2.1% | 17 | 24 | 11 | 84 | 167116 | ¥0.174614 |
| `DeepSeek-V4.1-Flash` | checked | 32/84 (38.1%) | 38.1% | 4.1% | 13 | 27 | 12 | 89 | 185723 | ¥0.193530 |
| `DeepSeek-V4.1-Flash` | rdkit_code | 58/84 (69.0%) | 69.0% | 5.5% | 5 | 9 | 11 | 101 | 216483 | ¥0.239089 |
| `DeepSeek-V4.1-Flash` | rdkit_mcp | 81/84 (96.4%) | 96.4% | 0.0% | 3 | 0 | 0 | 105 | 218878 | ¥0.224180 |
| `DeepSeek-V4.1-Flash` | molhands | 81/84 (96.4%) | 96.4% | 0.0% | 3 | 0 | 0 | 105 | 239386 | ¥0.244523 |
| `Qwen3.8-Flash` | freeform | 47/84 (56.0%) | 56.0% | 2.1% | 7 | 11 | 18 | 86 | 172343 | ¥0.185721 |
| `Qwen3.8-Flash` | checked | 52/84 (61.9%) | 61.9% | 4.1% | 6 | 7 | 18 | 89 | 172388 | ¥0.183602 |
| `Qwen3.8-Flash` | rdkit_code | 55/84 (65.5%) | 65.5% | 2.1% | 7 | 1 | 18 | 113 | 303059 | ¥0.370730 |
| `Qwen3.8-Flash` | rdkit_mcp | 84/84 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 109 | 227652 | ¥0.234539 |
| `Qwen3.8-Flash` | molhands | 79/84 (94.0%) | 94.0% | 5.5% | 0 | 5 | 0 | 114 | 261433 | ¥0.268847 |
| `GLM-4-FlashX` | freeform | 3/84 (3.6%) | 3.6% | 0.0% | 56 | 4 | 21 | 84 | 161046 | ¥0.016105 |
| `GLM-4-FlashX` | checked | 3/84 (3.6%) | 3.6% | 0.0% | 30 | 30 | 21 | 114 | 213421 | ¥0.021342 |
| `GLM-4-FlashX` | rdkit_code | 6/84 (7.1%) | 7.1% | 0.0% | 0 | 47 | 14 | 175 | 391482 | ¥0.039148 |
| `GLM-4-FlashX` | rdkit_mcp | 69/84 (82.1%) | 82.1% | 0.0% | 9 | 6 | 0 | 126 | 257919 | ¥0.025792 |
| `GLM-4-FlashX` | molhands | 78/84 (92.9%) | 92.9% | 0.0% | 6 | 0 | 0 | 105 | 231057 | ¥0.023106 |

## Real-molecule domains

| model | arm | electrolyte | lipid | natural_product | nfa | peptide | sugar | tadf |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | freeform | 6/12 | 4/12 | 3/12 | 3/12 | 5/12 | 8/12 | 3/12 |
| `DeepSeek-V4.1-Flash` | checked | 6/12 | 4/12 | 4/12 | 3/12 | 4/12 | 8/12 | 3/12 |
| `DeepSeek-V4.1-Flash` | rdkit_code | 10/12 | 12/12 | 11/12 | 3/12 | 9/12 | 9/12 | 4/12 |
| `DeepSeek-V4.1-Flash` | rdkit_mcp | 12/12 | 12/12 | 12/12 | 9/12 | 12/12 | 12/12 | 12/12 |
| `DeepSeek-V4.1-Flash` | molhands | 12/12 | 12/12 | 12/12 | 9/12 | 12/12 | 12/12 | 12/12 |
| `Qwen3.8-Flash` | freeform | 11/12 | 9/12 | 6/12 | 6/12 | 6/12 | 6/12 | 3/12 |
| `Qwen3.8-Flash` | checked | 12/12 | 9/12 | 6/12 | 8/12 | 6/12 | 8/12 | 3/12 |
| `Qwen3.8-Flash` | rdkit_code | 10/12 | 10/12 | 9/12 | 3/12 | 7/12 | 9/12 | 7/12 |
| `Qwen3.8-Flash` | rdkit_mcp | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| `Qwen3.8-Flash` | molhands | 11/12 | 10/12 | 10/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| `GLM-4-FlashX` | freeform | 3/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 |
| `GLM-4-FlashX` | checked | 3/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 |
| `GLM-4-FlashX` | rdkit_code | 0/12 | 0/12 | 0/12 | 3/12 | 3/12 | 0/12 | 0/12 |
| `GLM-4-FlashX` | rdkit_mcp | 12/12 | 12/12 | 12/12 | 6/12 | 6/12 | 9/12 | 12/12 |
| `GLM-4-FlashX` | molhands | 12/12 | 12/12 | 9/12 | 12/12 | 12/12 | 12/12 | 9/12 |

## MolHands paired advantage

- `DeepSeek-V4.1-Flash`: checked +58.3%, freeform +58.3%, rdkit_code +27.4%, rdkit_mcp +0.0%.
- `GLM-4-FlashX`: checked +89.3%, freeform +89.3%, rdkit_code +85.7%, rdkit_mcp +10.7%.
- `Qwen3.8-Flash`: checked +32.1%, freeform +38.1%, rdkit_code +28.6%, rdkit_mcp -6.0%.
