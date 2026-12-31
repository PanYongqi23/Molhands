# MolHands multi-model holdout suite

Models: `DeepSeek-V4.1-Flash`, `Qwen3.8-Flash`, `GLM-4-FlashX`; seeds: [0]; tasks: 40

Task-set SHA-256: `f15a1e51c5969a0809eca343f937fec00a5be8164cf5fa6c82fedb6880554ab9`

## Task coverage

| family | tasks |
| --- | ---: |
| atom_edit | 40 |

Interpret this suite only over the families listed above. A local-edit split is not an overall capability ranking against a chemistry MCP surface that may expose different operations.

## Overall

| model | arm | pooled success | seed mean | seed stdev | valid but wrong | invalid | rejection errors | calls | tokens | cost |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | freeform | 31/40 (77.5%) | 77.5% | 0.0% | 6 | 3 | 0 | 40 | 31071 | ¥0.036978 |
| `DeepSeek-V4.1-Flash` | checked | 27/40 (67.5%) | 67.5% | 0.0% | 2 | 11 | 0 | 45 | 34306 | ¥0.040449 |
| `DeepSeek-V4.1-Flash` | rdkit_code | 38/40 (95.0%) | 95.0% | 0.0% | 2 | 0 | 0 | 42 | 38144 | ¥0.050500 |
| `DeepSeek-V4.1-Flash` | rdkit_mcp | 37/40 (92.5%) | 92.5% | 0.0% | 3 | 0 | 0 | 40 | 44847 | ¥0.047382 |
| `DeepSeek-V4.1-Flash` | typed_tools | 40/40 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 40 | 58079 | ¥0.059239 |
| `DeepSeek-V4.1-Flash` | molhands | 40/40 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 40 | 59395 | ¥0.061293 |
| `Qwen3.8-Flash` | freeform | 26/40 (65.0%) | 65.0% | 0.0% | 13 | 1 | 0 | 40 | 29990 | ¥0.035712 |
| `Qwen3.8-Flash` | checked | 28/40 (70.0%) | 70.0% | 0.0% | 7 | 5 | 0 | 52 | 40552 | ¥0.048529 |
| `Qwen3.8-Flash` | rdkit_code | 40/40 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 43 | 55538 | ¥0.083066 |
| `Qwen3.8-Flash` | rdkit_mcp | 40/40 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 40 | 43426 | ¥0.046025 |
| `Qwen3.8-Flash` | typed_tools | 40/40 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 40 | 56074 | ¥0.057636 |
| `Qwen3.8-Flash` | molhands | 40/40 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 40 | 57753 | ¥0.060192 |
| `GLM-4-FlashX` | freeform | 10/40 (25.0%) | 25.0% | 0.0% | 29 | 1 | 0 | 40 | 30626 | ¥0.003063 |
| `GLM-4-FlashX` | checked | 9/40 (22.5%) | 22.5% | 0.0% | 2 | 29 | 0 | 69 | 56134 | ¥0.005613 |
| `GLM-4-FlashX` | rdkit_code | 0/40 (0.0%) | 0.0% | 0.0% | 0 | 40 | 0 | 80 | 62295 | ¥0.006230 |
| `GLM-4-FlashX` | rdkit_mcp | 40/40 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 40 | 43708 | ¥0.004371 |
| `GLM-4-FlashX` | typed_tools | 40/40 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 40 | 56860 | ¥0.005686 |
| `GLM-4-FlashX` | molhands | 40/40 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 40 | 58238 | ¥0.005824 |

## MolHands paired advantage

- `DeepSeek-V4.1-Flash`: freeform +22.5%, checked +32.5%, rdkit_code +5.0%, rdkit_mcp +7.5%, typed_tools +0.0%.
- `Qwen3.8-Flash`: freeform +35.0%, checked +30.0%, rdkit_code +0.0%, rdkit_mcp +0.0%, typed_tools +0.0%.
- `GLM-4-FlashX`: freeform +75.0%, checked +77.5%, rdkit_code +100.0%, rdkit_mcp +0.0%, typed_tools +0.0%.
