# MolHands multi-model holdout suite

Models: `DeepSeek-V4.1-Flash`, `Qwen3.8-Flash`, `GLM-4-FlashX`; seeds: [0]; tasks: 24

Task-set SHA-256: `7fc413e689c00e28ce9048108f5bb40b57a19f6aec156debf460897e6f651b4f`

## Task coverage

| family | tasks |
| --- | ---: |
| multistep | 24 |

Interpret this suite only over the families listed above. A local-edit split is not an overall capability ranking against a chemistry MCP surface that may expose different operations.

## Overall

| model | arm | pooled success | seed mean | seed stdev | valid but wrong | invalid | rejection errors | calls | tokens | cost |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | rdkit_code | 20/24 (83.3%) | 83.3% | 0.0% | 1 | 1 | 0 | 46 | 73769 | ¥0.096721 |
| `DeepSeek-V4.1-Flash` | molhands | 20/24 (83.3%) | 83.3% | 0.0% | 0 | 0 | 0 | 119 | 291319 | ¥0.298488 |
| `Qwen3.8-Flash` | rdkit_code | 20/24 (83.3%) | 83.3% | 0.0% | 1 | 0 | 0 | 43 | 94358 | ¥0.135028 |
| `Qwen3.8-Flash` | molhands | 24/24 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 120 | 294655 | ¥0.304233 |
| `GLM-4-FlashX` | rdkit_code | 0/24 (0.0%) | 0.0% | 0.0% | 3 | 17 | 0 | 46 | 44758 | ¥0.004476 |
| `GLM-4-FlashX` | molhands | 8/24 (33.3%) | 33.3% | 0.0% | 5 | 0 | 0 | 102 | 206009 | ¥0.020601 |

## MolHands paired advantage

- `DeepSeek-V4.1-Flash`: rdkit_code +0.0%.
- `Qwen3.8-Flash`: rdkit_code +16.7%.
- `GLM-4-FlashX`: rdkit_code +33.3%.
