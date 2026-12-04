# MolHands multi-model holdout suite

Models: `DeepSeek-V4.1-Flash`, `Qwen3.8-Flash`, `GLM-4-FlashX`; seeds: [0]; tasks: 58

Task-set SHA-256: `0fab783b359c2a7a36a17c402b664868ed756dd5fbb3d9598fa2df14ef56c5db`

## Task coverage

| family | tasks |
| --- | ---: |
| atom_edit | 10 |
| bond_edit | 10 |
| fused_ring | 12 |
| fused_search | 6 |
| reject | 10 |
| substructure_replace | 10 |

Interpret this suite only over the families listed above. A local-edit split is not an overall capability ranking against a chemistry MCP surface that may expose different operations.

## Overall

| model | arm | pooled success | seed mean | seed stdev | valid but wrong | invalid | rejection errors | calls | tokens | cost |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | freeform | 20/58 (34.5%) | 34.5% | 0.0% | 8 | 20 | 10 | 58 | 56587 | ¥0.060080 |
| `DeepSeek-V4.1-Flash` | checked | 19/58 (32.8%) | 32.8% | 0.0% | 5 | 24 | 10 | 61 | 61663 | ¥0.065340 |
| `DeepSeek-V4.1-Flash` | rdkit_code | 38/58 (65.5%) | 65.5% | 0.0% | 9 | 1 | 10 | 64 | 70357 | ¥0.084638 |
| `DeepSeek-V4.1-Flash` | rdkit_mcp | 36/58 (62.1%) | 62.1% | 0.0% | 12 | 6 | 0 | 96 | 115600 | ¥0.121890 |
| `DeepSeek-V4.1-Flash` | molhands | 58/58 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 69 | 104085 | ¥0.107705 |
| `Qwen3.8-Flash` | freeform | 27/58 (46.6%) | 46.6% | 0.0% | 16 | 5 | 10 | 58 | 52287 | ¥0.055163 |
| `Qwen3.8-Flash` | checked | 26/58 (44.8%) | 44.8% | 0.0% | 16 | 6 | 10 | 69 | 68920 | ¥0.074044 |
| `Qwen3.8-Flash` | rdkit_code | 36/58 (62.1%) | 62.1% | 0.0% | 6 | 0 | 10 | 76 | 124570 | ¥0.168865 |
| `Qwen3.8-Flash` | rdkit_mcp | 36/58 (62.1%) | 62.1% | 0.0% | 7 | 11 | 0 | 94 | 102135 | ¥0.109156 |
| `Qwen3.8-Flash` | molhands | 56/58 (96.6%) | 96.6% | 0.0% | 0 | 0 | 2 | 72 | 103616 | ¥0.108391 |
| `GLM-4-FlashX` | freeform | 12/58 (20.7%) | 20.7% | 0.0% | 22 | 14 | 10 | 58 | 53705 | ¥0.005371 |
| `GLM-4-FlashX` | checked | 11/58 (19.0%) | 19.0% | 0.0% | 15 | 22 | 10 | 80 | 78023 | ¥0.007802 |
| `GLM-4-FlashX` | rdkit_code | 5/58 (8.6%) | 8.6% | 0.0% | 2 | 34 | 9 | 112 | 121433 | ¥0.012143 |
| `GLM-4-FlashX` | rdkit_mcp | 36/58 (62.1%) | 62.1% | 0.0% | 6 | 12 | 2 | 92 | 96595 | ¥0.009660 |
| `GLM-4-FlashX` | molhands | 45/58 (77.6%) | 77.6% | 0.0% | 0 | 7 | 6 | 75 | 110638 | ¥0.011064 |

## MolHands paired advantage

- `DeepSeek-V4.1-Flash`: checked +67.2%, freeform +65.5%, rdkit_code +34.5%, rdkit_mcp +37.9%.
- `GLM-4-FlashX`: checked +58.6%, freeform +56.9%, rdkit_code +69.0%, rdkit_mcp +15.5%.
- `Qwen3.8-Flash`: checked +51.7%, freeform +50.0%, rdkit_code +34.5%, rdkit_mcp +34.5%.
