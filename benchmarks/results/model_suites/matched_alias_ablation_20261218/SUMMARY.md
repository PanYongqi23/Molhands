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
| `DeepSeek-V4.1-Flash` | molhands_no_lineage | 24/24 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 120 | 226076 | ¥0.229716 |
| `DeepSeek-V4.1-Flash` | typed_tools | 24/24 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 120 | 226457 | ¥0.230073 |
| `DeepSeek-V4.1-Flash` | molhands | 13/24 (54.2%) | 54.2% | 0.0% | 11 | 0 | 0 | 120 | 243297 | ¥0.249391 |
| `Qwen3.8-Flash` | molhands_no_lineage | 24/24 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 120 | 213000 | ¥0.217152 |
| `Qwen3.8-Flash` | typed_tools | 24/24 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 120 | 214509 | ¥0.219210 |
| `Qwen3.8-Flash` | molhands | 24/24 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 120 | 238473 | ¥0.246366 |
| `GLM-4-FlashX` | molhands_no_lineage | 0/24 (0.0%) | 0.0% | 0.0% | 0 | 0 | 0 | 96 | 162336 | ¥0.016234 |
| `GLM-4-FlashX` | typed_tools | 0/24 (0.0%) | 0.0% | 0.0% | 0 | 0 | 0 | 96 | 163104 | ¥0.016310 |
| `GLM-4-FlashX` | molhands | 0/24 (0.0%) | 0.0% | 0.0% | 0 | 0 | 0 | 96 | 170225 | ¥0.017023 |

## MolHands paired advantage

- `DeepSeek-V4.1-Flash`: molhands_no_lineage -45.8%, typed_tools -45.8%.
- `Qwen3.8-Flash`: molhands_no_lineage +0.0%, typed_tools +0.0%.
- `GLM-4-FlashX`: molhands_no_lineage +0.0%, typed_tools +0.0%.
