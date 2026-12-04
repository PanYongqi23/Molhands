# MolHands multi-model holdout suite

Models: `DeepSeek-V4.1-Flash`, `Qwen3.8-Flash`, `GLM-4-FlashX`; seeds: [0, 1, 2]; tasks: 12

Task-set SHA-256: `75643d7bcb97c2b91fecf48cbd4f39b9c7b23a84a1e4545a989dd67975af51c9`

## Task coverage

| family | tasks |
| --- | ---: |
| fused_ring | 12 |

Interpret this suite only over the families listed above. A local-edit split is not an overall capability ranking against a chemistry MCP surface that may expose different operations.

## Overall

| model | arm | pooled success | seed mean | seed stdev | valid but wrong | invalid | rejection errors | calls | tokens | cost |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | freeform | 0/36 (0.0%) | 0.0% | 0.0% | 1 | 35 | 0 | 36 | 71049 | ¥0.074787 |
| `DeepSeek-V4.1-Flash` | checked | 0/36 (0.0%) | 0.0% | 0.0% | 0 | 36 | 0 | 36 | 71069 | ¥0.074856 |
| `DeepSeek-V4.1-Flash` | rdkit_code | 8/36 (22.2%) | 22.2% | 19.2% | 19 | 9 | 0 | 58 | 127324 | ¥0.154313 |
| `DeepSeek-V4.1-Flash` | rdkit_mcp | 0/36 (0.0%) | 0.0% | 0.0% | 34 | 2 | 0 | 44 | 93290 | ¥0.094690 |
| `DeepSeek-V4.1-Flash` | molhands | 36/36 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 36 | 100024 | ¥0.102459 |
| `Qwen3.8-Flash` | freeform | 0/36 (0.0%) | 0.0% | 0.0% | 16 | 20 | 0 | 38 | 75103 | ¥0.082511 |
| `Qwen3.8-Flash` | checked | 0/36 (0.0%) | 0.0% | 0.0% | 3 | 33 | 0 | 58 | 114530 | ¥0.123996 |
| `Qwen3.8-Flash` | rdkit_code | 1/36 (2.8%) | 2.8% | 4.8% | 5 | 2 | 0 | 74 | 226857 | ¥0.308496 |
| `Qwen3.8-Flash` | rdkit_mcp | 0/36 (0.0%) | 0.0% | 0.0% | 28 | 7 | 0 | 52 | 112215 | ¥0.114236 |
| `Qwen3.8-Flash` | molhands | 36/36 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 36 | 94499 | ¥0.097611 |
| `GLM-4-FlashX` | freeform | 0/36 (0.0%) | 0.0% | 0.0% | 22 | 12 | 0 | 38 | 76979 | ¥0.007698 |
| `GLM-4-FlashX` | checked | 0/36 (0.0%) | 0.0% | 0.0% | 11 | 24 | 0 | 59 | 112084 | ¥0.011208 |
| `GLM-4-FlashX` | rdkit_code | 0/36 (0.0%) | 0.0% | 0.0% | 1 | 32 | 0 | 78 | 142130 | ¥0.014213 |
| `GLM-4-FlashX` | rdkit_mcp | 0/36 (0.0%) | 0.0% | 0.0% | 36 | 0 | 0 | 36 | 76101 | ¥0.007610 |
| `GLM-4-FlashX` | molhands | 36/36 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 36 | 94922 | ¥0.009492 |

## MolHands paired advantage

- `DeepSeek-V4.1-Flash`: freeform +100.0%, checked +100.0%, rdkit_code +77.8%, rdkit_mcp +100.0%.
- `Qwen3.8-Flash`: freeform +100.0%, checked +100.0%, rdkit_code +97.2%, rdkit_mcp +100.0%.
- `GLM-4-FlashX`: freeform +100.0%, checked +100.0%, rdkit_code +100.0%, rdkit_mcp +100.0%.
