# MolHands multi-model holdout suite

Models: `DeepSeek-V4.1-Flash`, `Qwen3.8-Flash`, `GLM-4-FlashX`; seeds: [0]; tasks: 24

Task-set SHA-256: `8824e8bf04d8e761cbb5deb64e980e43e511957821219771be213ced10323271`

## Task coverage

| family | tasks |
| --- | ---: |
| multistep | 24 |

Interpret this suite only over the families listed above. A local-edit split is not an overall capability ranking against a chemistry MCP surface that may expose different operations.

## Overall

| model | arm | pooled success | seed mean | seed stdev | valid but wrong | invalid | rejection errors | calls | tokens | cost |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | rdkit_code | 13/24 (54.2%) | 54.2% | 0.0% | 11 | 0 | 0 | 24 | 32422 | ¥0.044319 |
| `DeepSeek-V4.1-Flash` | molhands | 14/24 (58.3%) | 58.3% | 0.0% | 10 | 0 | 0 | 120 | 243209 | ¥0.249300 |
| `Qwen3.8-Flash` | rdkit_code | 11/24 (45.8%) | 45.8% | 0.0% | 11 | 0 | 0 | 36 | 76773 | ¥0.111157 |
| `Qwen3.8-Flash` | molhands | 24/24 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 120 | 238765 | ¥0.246786 |
| `GLM-4-FlashX` | rdkit_code | 0/24 (0.0%) | 0.0% | 0.0% | 0 | 16 | 0 | 55 | 81019 | ¥0.008102 |
| `GLM-4-FlashX` | molhands | 0/24 (0.0%) | 0.0% | 0.0% | 0 | 0 | 0 | 96 | 170099 | ¥0.017010 |

## MolHands paired advantage

- `DeepSeek-V4.1-Flash`: rdkit_code +4.2%.
- `Qwen3.8-Flash`: rdkit_code +54.2%.
- `GLM-4-FlashX`: rdkit_code +0.0%.
