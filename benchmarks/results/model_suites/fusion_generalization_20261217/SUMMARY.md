# MolHands multi-model holdout suite

Models: `DeepSeek-V4.1-Flash`, `Qwen3.8-Flash`, `GLM-4-FlashX`; seeds: [0, 1, 2]; tasks: 18

Task-set SHA-256: `0b6565ed1d008b27b4205955df4f492d27af6906af90ce8ae624074415778132`

## Task coverage

| family | tasks |
| --- | ---: |
| fused_ring | 18 |

Interpret this suite only over the families listed above. A local-edit split is not an overall capability ranking against a chemistry MCP surface that may expose different operations.

## Overall

| model | arm | pooled success | seed mean | seed stdev | valid but wrong | invalid | rejection errors | calls | tokens | cost |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | freeform | 0/54 (0.0%) | 0.0% | 0.0% | 0 | 54 | 0 | 54 | 81807 | ¥0.087586 |
| `DeepSeek-V4.1-Flash` | rdkit_code | 11/54 (20.4%) | 20.4% | 3.2% | 19 | 24 | 0 | 91 | 185801 | ¥0.232328 |
| `DeepSeek-V4.1-Flash` | rdkit_mcp | 0/54 (0.0%) | 0.0% | 0.0% | 41 | 13 | 0 | 92 | 155580 | ¥0.158375 |
| `DeepSeek-V4.1-Flash` | molhands | 54/54 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 54 | 132352 | ¥0.135960 |
| `Qwen3.8-Flash` | freeform | 0/54 (0.0%) | 0.0% | 0.0% | 9 | 45 | 0 | 56 | 85635 | ¥0.094968 |
| `Qwen3.8-Flash` | rdkit_code | 1/54 (1.9%) | 1.9% | 3.2% | 4 | 12 | 0 | 111 | 296664 | ¥0.406413 |
| `Qwen3.8-Flash` | rdkit_mcp | 0/54 (0.0%) | 0.0% | 0.0% | 21 | 33 | 0 | 121 | 192181 | ¥0.196079 |
| `Qwen3.8-Flash` | molhands | 54/54 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 54 | 125188 | ¥0.129748 |
| `GLM-4-FlashX` | freeform | 0/54 (0.0%) | 0.0% | 0.0% | 30 | 20 | 0 | 58 | 95415 | ¥0.009542 |
| `GLM-4-FlashX` | rdkit_code | 0/54 (0.0%) | 0.0% | 0.0% | 0 | 52 | 0 | 113 | 172005 | ¥0.017201 |
| `GLM-4-FlashX` | rdkit_mcp | 0/54 (0.0%) | 0.0% | 0.0% | 51 | 3 | 0 | 60 | 101361 | ¥0.010136 |
| `GLM-4-FlashX` | molhands | 54/54 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 54 | 126460 | ¥0.012646 |

## MolHands paired advantage

- `DeepSeek-V4.1-Flash`: freeform +100.0%, rdkit_code +79.6%, rdkit_mcp +100.0%.
- `Qwen3.8-Flash`: freeform +100.0%, rdkit_code +98.1%, rdkit_mcp +100.0%.
- `GLM-4-FlashX`: freeform +100.0%, rdkit_code +100.0%, rdkit_mcp +100.0%.
