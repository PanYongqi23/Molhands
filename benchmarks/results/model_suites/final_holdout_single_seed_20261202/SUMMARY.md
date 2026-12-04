# MolHands multi-model holdout suite

Models: `DeepSeek-V4.1-Flash`, `Qwen3.8-Flash`, `GLM-4-FlashX`; seeds: [0]; tasks: 28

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
| `DeepSeek-V4.1-Flash` | freeform | 10/28 (35.7%) | 35.7% | 0.0% | 7 | 7 | 4 | 28 | 55675 | N/A |
| `DeepSeek-V4.1-Flash` | checked | 10/28 (35.7%) | 35.7% | 0.0% | 4 | 10 | 4 | 31 | 65768 | N/A |
| `DeepSeek-V4.1-Flash` | rdkit_code | 21/28 (75.0%) | 75.0% | 0.0% | 2 | 2 | 3 | 33 | 69527 | N/A |
| `DeepSeek-V4.1-Flash` | rdkit_mcp | 27/28 (96.4%) | 96.4% | 0.0% | 1 | 0 | 0 | 35 | 72970 | N/A |
| `DeepSeek-V4.1-Flash` | molhands | 27/28 (96.4%) | 96.4% | 0.0% | 1 | 0 | 0 | 35 | 79778 | N/A |
| `Qwen3.8-Flash` | freeform | 16/28 (57.1%) | 57.1% | 0.0% | 2 | 4 | 6 | 29 | 58615 | N/A |
| `Qwen3.8-Flash` | checked | 18/28 (64.3%) | 64.3% | 0.0% | 2 | 2 | 6 | 29 | 55341 | N/A |
| `Qwen3.8-Flash` | rdkit_code | 18/28 (64.3%) | 64.3% | 0.0% | 1 | 0 | 7 | 40 | 114841 | N/A |
| `Qwen3.8-Flash` | rdkit_mcp | 28/28 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 36 | 74352 | N/A |
| `Qwen3.8-Flash` | molhands | 26/28 (92.9%) | 92.9% | 0.0% | 0 | 2 | 0 | 38 | 86797 | N/A |
| `GLM-4-FlashX` | freeform | 1/28 (3.6%) | 3.6% | 0.0% | 19 | 1 | 7 | 28 | 53687 | N/A |
| `GLM-4-FlashX` | checked | 1/28 (3.6%) | 3.6% | 0.0% | 10 | 10 | 7 | 38 | 71135 | N/A |
| `GLM-4-FlashX` | rdkit_code | 2/28 (7.1%) | 7.1% | 0.0% | 0 | 16 | 5 | 59 | 130451 | N/A |
| `GLM-4-FlashX` | rdkit_mcp | 23/28 (82.1%) | 82.1% | 0.0% | 3 | 2 | 0 | 42 | 85973 | N/A |
| `GLM-4-FlashX` | molhands | 26/28 (92.9%) | 92.9% | 0.0% | 2 | 0 | 0 | 35 | 77015 | N/A |

## Real-molecule domains

| model | arm | electrolyte | lipid | natural_product | nfa | peptide | sugar | tadf |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | freeform | 2/4 | 1/4 | 1/4 | 1/4 | 2/4 | 2/4 | 1/4 |
| `DeepSeek-V4.1-Flash` | checked | 2/4 | 2/4 | 1/4 | 1/4 | 1/4 | 2/4 | 1/4 |
| `DeepSeek-V4.1-Flash` | rdkit_code | 4/4 | 4/4 | 4/4 | 1/4 | 3/4 | 3/4 | 2/4 |
| `DeepSeek-V4.1-Flash` | rdkit_mcp | 4/4 | 4/4 | 4/4 | 3/4 | 4/4 | 4/4 | 4/4 |
| `DeepSeek-V4.1-Flash` | molhands | 4/4 | 4/4 | 4/4 | 3/4 | 4/4 | 4/4 | 4/4 |
| `Qwen3.8-Flash` | freeform | 4/4 | 3/4 | 2/4 | 2/4 | 2/4 | 2/4 | 1/4 |
| `Qwen3.8-Flash` | checked | 4/4 | 3/4 | 2/4 | 3/4 | 2/4 | 3/4 | 1/4 |
| `Qwen3.8-Flash` | rdkit_code | 3/4 | 3/4 | 3/4 | 1/4 | 2/4 | 3/4 | 3/4 |
| `Qwen3.8-Flash` | rdkit_mcp | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 |
| `Qwen3.8-Flash` | molhands | 4/4 | 3/4 | 3/4 | 4/4 | 4/4 | 4/4 | 4/4 |
| `GLM-4-FlashX` | freeform | 1/4 | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 |
| `GLM-4-FlashX` | checked | 1/4 | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 |
| `GLM-4-FlashX` | rdkit_code | 0/4 | 0/4 | 0/4 | 1/4 | 1/4 | 0/4 | 0/4 |
| `GLM-4-FlashX` | rdkit_mcp | 4/4 | 4/4 | 4/4 | 2/4 | 2/4 | 3/4 | 4/4 |
| `GLM-4-FlashX` | molhands | 4/4 | 4/4 | 3/4 | 4/4 | 4/4 | 4/4 | 3/4 |

## MolHands paired advantage

- `DeepSeek-V4.1-Flash`: checked +60.7%, freeform +60.7%, rdkit_code +21.4%, rdkit_mcp +0.0%.
- `GLM-4-FlashX`: checked +89.3%, freeform +89.3%, rdkit_code +85.7%, rdkit_mcp +10.7%.
- `Qwen3.8-Flash`: checked +28.6%, freeform +35.7%, rdkit_code +28.6%, rdkit_mcp -7.1%.
