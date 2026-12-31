# MolHands multi-model holdout suite

Models: `DeepSeek-V4.1-Flash`, `Qwen3.8-Flash`, `GLM-4-FlashX`; seeds: [0]; tasks: 48

Task-set SHA-256: `581cddeb1724e83514f977d892e43a1c337a4429288f970496e09a705c6d46d8`

## Task coverage

| family | tasks |
| --- | ---: |
| atom_edit | 16 |
| bond_edit | 16 |
| substructure_replace | 16 |

Interpret this suite only over the families listed above. A local-edit split is not an overall capability ranking against a chemistry MCP surface that may expose different operations.

## Overall

| model | arm | pooled success | seed mean | seed stdev | valid but wrong | invalid | rejection errors | calls | tokens | cost |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | freeform | 13/48 (27.1%) | 27.1% | 0.0% | 11 | 24 | 0 | 48 | 94852 | ¥0.099174 |
| `DeepSeek-V4.1-Flash` | rdkit_code | 39/48 (81.2%) | 81.2% | 0.0% | 5 | 3 | 0 | 60 | 127169 | ¥0.142123 |
| `DeepSeek-V4.1-Flash` | rdkit_mcp | 37/48 (77.1%) | 77.1% | 0.0% | 11 | 0 | 0 | 48 | 113890 | ¥0.116721 |
| `DeepSeek-V4.1-Flash` | molhands | 48/48 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 48 | 131874 | ¥0.134449 |
| `Qwen3.8-Flash` | freeform | 30/48 (62.5%) | 62.5% | 0.0% | 16 | 2 | 0 | 48 | 92375 | ¥0.097772 |
| `Qwen3.8-Flash` | rdkit_code | 44/48 (91.7%) | 91.7% | 0.0% | 4 | 0 | 0 | 57 | 150967 | ¥0.187155 |
| `Qwen3.8-Flash` | rdkit_mcp | 48/48 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 48 | 110159 | ¥0.113498 |
| `Qwen3.8-Flash` | molhands | 48/48 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 48 | 127860 | ¥0.131490 |
| `GLM-4-FlashX` | freeform | 4/48 (8.3%) | 8.3% | 0.0% | 41 | 3 | 0 | 48 | 92702 | ¥0.009270 |
| `GLM-4-FlashX` | rdkit_code | 9/48 (18.8%) | 18.8% | 0.0% | 1 | 35 | 0 | 91 | 186704 | ¥0.018670 |
| `GLM-4-FlashX` | rdkit_mcp | 41/48 (85.4%) | 85.4% | 0.0% | 6 | 1 | 0 | 54 | 126874 | ¥0.012687 |
| `GLM-4-FlashX` | molhands | 38/48 (79.2%) | 79.2% | 0.0% | 10 | 0 | 0 | 48 | 127731 | ¥0.012773 |

## Real-molecule domains

| model | arm | electrolyte | lipid | natural_product | nfa | peptide | sugar | tadf |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | freeform | 5/12 | 2/11 | 1/6 | 1/6 | 2/8 | 0/2 | 2/3 |
| `DeepSeek-V4.1-Flash` | rdkit_code | 12/12 | 10/11 | 4/6 | 3/6 | 6/8 | 1/2 | 3/3 |
| `DeepSeek-V4.1-Flash` | rdkit_mcp | 10/12 | 7/11 | 6/6 | 4/6 | 8/8 | 1/2 | 1/3 |
| `DeepSeek-V4.1-Flash` | molhands | 12/12 | 11/11 | 6/6 | 6/6 | 8/8 | 2/2 | 3/3 |
| `Qwen3.8-Flash` | freeform | 10/12 | 5/11 | 2/6 | 4/6 | 5/8 | 1/2 | 3/3 |
| `Qwen3.8-Flash` | rdkit_code | 12/12 | 11/11 | 5/6 | 4/6 | 8/8 | 1/2 | 3/3 |
| `Qwen3.8-Flash` | rdkit_mcp | 12/12 | 11/11 | 6/6 | 6/6 | 8/8 | 2/2 | 3/3 |
| `Qwen3.8-Flash` | molhands | 12/12 | 11/11 | 6/6 | 6/6 | 8/8 | 2/2 | 3/3 |
| `GLM-4-FlashX` | freeform | 3/12 | 0/11 | 0/6 | 1/6 | 0/8 | 0/2 | 0/3 |
| `GLM-4-FlashX` | rdkit_code | 2/12 | 2/11 | 2/6 | 0/6 | 3/8 | 0/2 | 0/3 |
| `GLM-4-FlashX` | rdkit_mcp | 12/12 | 8/11 | 5/6 | 5/6 | 6/8 | 2/2 | 3/3 |
| `GLM-4-FlashX` | molhands | 9/12 | 9/11 | 5/6 | 5/6 | 7/8 | 1/2 | 2/3 |

## MolHands paired advantage

- `DeepSeek-V4.1-Flash`: freeform +72.9%, rdkit_code +18.8%, rdkit_mcp +22.9%.
- `Qwen3.8-Flash`: freeform +37.5%, rdkit_code +8.3%, rdkit_mcp +0.0%.
- `GLM-4-FlashX`: freeform +70.8%, rdkit_code +60.4%, rdkit_mcp -6.2%.
