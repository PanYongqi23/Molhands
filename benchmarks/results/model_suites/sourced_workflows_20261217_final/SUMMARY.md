# MolHands multi-model holdout suite

Models: `DeepSeek-V4.1-Flash`, `Qwen3.8-Flash`, `GLM-4-FlashX`; seeds: [0, 1, 2]; tasks: 3

Task-set SHA-256: `50e0904b9eb8e1c98a07417da449d526b0451ae339b87b72f36d4ace50a09418`

## Task coverage

| family | tasks |
| --- | ---: |
| atom_edit | 1 |
| stereo_edit | 1 |
| substructure_replace | 1 |

Interpret this suite only over the families listed above. A local-edit split is not an overall capability ranking against a chemistry MCP surface that may expose different operations.

## Overall

| model | arm | pooled success | seed mean | seed stdev | valid but wrong | invalid | rejection errors | calls | tokens | cost |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | freeform | 9/9 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 9 | 35768 | ¥0.036744 |
| `DeepSeek-V4.1-Flash` | rdkit_mcp | 9/9 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 9 | 37980 | ¥0.038571 |
| `DeepSeek-V4.1-Flash` | molhands | 9/9 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 9 | 41040 | ¥0.041499 |
| `Qwen3.8-Flash` | freeform | 9/9 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 9 | 34879 | ¥0.036020 |
| `Qwen3.8-Flash` | rdkit_mcp | 9/9 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 9 | 36922 | ¥0.037583 |
| `Qwen3.8-Flash` | molhands | 9/9 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 9 | 39723 | ¥0.040348 |
| `GLM-4-FlashX` | freeform | 0/9 (0.0%) | 0.0% | 0.0% | 9 | 0 | 0 | 9 | 34022 | ¥0.003402 |
| `GLM-4-FlashX` | rdkit_mcp | 0/9 (0.0%) | 0.0% | 0.0% | 3 | 6 | 0 | 21 | 104931 | ¥0.010493 |
| `GLM-4-FlashX` | molhands | 0/9 (0.0%) | 0.0% | 0.0% | 3 | 3 | 0 | 15 | 74084 | ¥0.007408 |

## MolHands paired advantage

- `DeepSeek-V4.1-Flash`: freeform +0.0%, rdkit_mcp +0.0%.
- `Qwen3.8-Flash`: freeform +0.0%, rdkit_mcp +0.0%.
- `GLM-4-FlashX`: freeform +0.0%, rdkit_mcp +0.0%.
