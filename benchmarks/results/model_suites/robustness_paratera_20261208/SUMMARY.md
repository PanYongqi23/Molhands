# MolHands multi-model holdout suite

Models: `DeepSeek-V4.1-Flash`, `Qwen3.8-Flash`, `GLM-4-FlashX`; seeds: [0]; tasks: 54

Task-set SHA-256: `e1519ff8fb75b5cc896de4195e3b6042b1f506de010a0ee1b6fbcd5433ebb850`

## Task coverage

| family | tasks |
| --- | ---: |
| atom_edit | 12 |
| bond_edit | 12 |
| fused_ring | 6 |
| multistep | 6 |
| stereo_edit | 12 |
| substructure_replace | 6 |

Interpret this suite only over the families listed above. A local-edit split is not an overall capability ranking against a chemistry MCP surface that may expose different operations.

## Overall

| model | arm | pooled success | seed mean | seed stdev | valid but wrong | invalid | rejection errors | calls | tokens | cost |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | freeform | 18/54 (33.3%) | 33.3% | 0.0% | 12 | 24 | 0 | 54 | 88804 | ¥0.093964 |
| `DeepSeek-V4.1-Flash` | rdkit_mcp | 38/54 (70.4%) | 70.4% | 0.0% | 16 | 0 | 0 | 58 | 108794 | ¥0.111094 |
| `DeepSeek-V4.1-Flash` | molhands | 53/54 (98.1%) | 98.1% | 0.0% | 1 | 0 | 0 | 63 | 139970 | ¥0.143187 |
| `Qwen3.8-Flash` | freeform | 32/54 (59.3%) | 59.3% | 0.0% | 14 | 7 | 0 | 55 | 89817 | ¥0.097351 |
| `Qwen3.8-Flash` | rdkit_mcp | 40/54 (74.1%) | 74.1% | 0.0% | 11 | 3 | 0 | 60 | 126839 | ¥0.130254 |
| `Qwen3.8-Flash` | molhands | 54/54 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 62 | 132833 | ¥0.137258 |
| `GLM-4-FlashX` | freeform | 2/54 (3.7%) | 3.7% | 0.0% | 47 | 5 | 0 | 54 | 84836 | ¥0.008484 |
| `GLM-4-FlashX` | rdkit_mcp | 30/54 (55.6%) | 55.6% | 0.0% | 15 | 9 | 0 | 74 | 150636 | ¥0.015064 |
| `GLM-4-FlashX` | molhands | 51/54 (94.4%) | 94.4% | 0.0% | 0 | 0 | 0 | 67 | 141097 | ¥0.014110 |

## Real-molecule domains

| model | arm | electrolyte | nfa | peptide | sugar | tadf |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | freeform | 3/10 | 3/6 | 1/4 | 1/4 | 0/6 |
| `DeepSeek-V4.1-Flash` | rdkit_mcp | 10/10 | 6/6 | 4/4 | 4/4 | 5/6 |
| `DeepSeek-V4.1-Flash` | molhands | 10/10 | 6/6 | 4/4 | 4/4 | 6/6 |
| `Qwen3.8-Flash` | freeform | 10/10 | 6/6 | 0/4 | 4/4 | 2/6 |
| `Qwen3.8-Flash` | rdkit_mcp | 10/10 | 6/6 | 4/4 | 4/4 | 6/6 |
| `Qwen3.8-Flash` | molhands | 10/10 | 6/6 | 4/4 | 4/4 | 6/6 |
| `GLM-4-FlashX` | freeform | 2/10 | 0/6 | 0/4 | 0/4 | 0/6 |
| `GLM-4-FlashX` | rdkit_mcp | 10/10 | 6/6 | 4/4 | 4/4 | 6/6 |
| `GLM-4-FlashX` | molhands | 10/10 | 6/6 | 4/4 | 4/4 | 6/6 |

## MolHands paired advantage

- `DeepSeek-V4.1-Flash`: freeform +64.8%, rdkit_mcp +27.8%.
- `Qwen3.8-Flash`: freeform +40.7%, rdkit_mcp +25.9%.
- `GLM-4-FlashX`: freeform +90.7%, rdkit_mcp +38.9%.
