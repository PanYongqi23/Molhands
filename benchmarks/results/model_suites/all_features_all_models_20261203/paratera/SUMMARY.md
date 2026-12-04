# MolHands multi-model holdout suite

Models: `DeepSeek-V4.1-Flash`, `Qwen3.8-Flash`, `GLM-4-FlashX`; seeds: [0]; tasks: 70

Task-set SHA-256: `3814afa1d7994f4d1b0a35c8f5463569b140790a7b902161cde3f76cd54915b6`

## Task coverage

| family | tasks |
| --- | ---: |
| atom_edit | 7 |
| bond_edit | 7 |
| fused_ring | 12 |
| multistep | 15 |
| reject | 7 |
| stereo_edit | 15 |
| substructure_replace | 7 |

Interpret this suite only over the families listed above. A local-edit split is not an overall capability ranking against a chemistry MCP surface that may expose different operations.

## Overall

| model | arm | pooled success | seed mean | seed stdev | valid but wrong | invalid | rejection errors | calls | tokens | cost |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | freeform | 19/70 (27.1%) | 27.1% | 0.0% | 7 | 35 | 9 | 70 | 131703 | ¥0.138014 |
| `DeepSeek-V4.1-Flash` | checked | 21/70 (30.0%) | 30.0% | 0.0% | 3 | 38 | 8 | 72 | 141350 | ¥0.147801 |
| `DeepSeek-V4.1-Flash` | rdkit_code | 42/70 (60.0%) | 60.0% | 0.0% | 14 | 4 | 9 | 81 | 166210 | ¥0.188414 |
| `DeepSeek-V4.1-Flash` | rdkit_mcp | 37/70 (52.9%) | 52.9% | 0.0% | 27 | 1 | 5 | 85 | 181065 | ¥0.184806 |
| `DeepSeek-V4.1-Flash` | molhands | 70/70 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 101 | 237081 | ¥0.242156 |
| `Qwen3.8-Flash` | freeform | 30/70 (42.9%) | 42.9% | 0.0% | 18 | 10 | 11 | 72 | 135198 | ¥0.145995 |
| `Qwen3.8-Flash` | checked | 30/70 (42.9%) | 42.9% | 0.0% | 15 | 14 | 11 | 83 | 151790 | ¥0.161383 |
| `Qwen3.8-Flash` | rdkit_code | 39/70 (55.7%) | 55.7% | 0.0% | 6 | 1 | 11 | 97 | 248039 | ¥0.316921 |
| `Qwen3.8-Flash` | rdkit_mcp | 37/70 (52.9%) | 52.9% | 0.0% | 25 | 4 | 4 | 104 | 210250 | ¥0.215510 |
| `Qwen3.8-Flash` | molhands | 70/70 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 103 | 235496 | ¥0.242594 |
| `GLM-4-FlashX` | freeform | 7/70 (10.0%) | 10.0% | 0.0% | 36 | 15 | 12 | 70 | 125343 | ¥0.012534 |
| `GLM-4-FlashX` | checked | 7/70 (10.0%) | 10.0% | 0.0% | 17 | 33 | 12 | 101 | 194983 | ¥0.019498 |
| `GLM-4-FlashX` | rdkit_code | 3/70 (4.3%) | 4.3% | 0.0% | 0 | 50 | 8 | 156 | 301105 | ¥0.030111 |
| `GLM-4-FlashX` | rdkit_mcp | 24/70 (34.3%) | 34.3% | 0.0% | 33 | 7 | 5 | 97 | 204659 | ¥0.020466 |
| `GLM-4-FlashX` | molhands | 60/70 (85.7%) | 85.7% | 0.0% | 1 | 0 | 0 | 119 | 256020 | ¥0.025602 |

## Real-molecule domains

| model | arm | electrolyte | lipid | natural_product | nfa | peptide | sugar | tadf |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | freeform | 2/4 | 1/4 | 0/4 | 1/4 | 3/4 | 3/4 | 1/4 |
| `DeepSeek-V4.1-Flash` | checked | 2/4 | 1/4 | 1/4 | 1/4 | 3/4 | 3/4 | 1/4 |
| `DeepSeek-V4.1-Flash` | rdkit_code | 3/4 | 4/4 | 4/4 | 0/4 | 3/4 | 3/4 | 1/4 |
| `DeepSeek-V4.1-Flash` | rdkit_mcp | 4/4 | 4/4 | 4/4 | 4/4 | 3/4 | 3/4 | 3/4 |
| `DeepSeek-V4.1-Flash` | molhands | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 |
| `Qwen3.8-Flash` | freeform | 3/4 | 3/4 | 2/4 | 2/4 | 2/4 | 3/4 | 1/4 |
| `Qwen3.8-Flash` | checked | 3/4 | 2/4 | 3/4 | 2/4 | 2/4 | 3/4 | 1/4 |
| `Qwen3.8-Flash` | rdkit_code | 4/4 | 3/4 | 3/4 | 1/4 | 2/4 | 3/4 | 3/4 |
| `Qwen3.8-Flash` | rdkit_mcp | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 |
| `Qwen3.8-Flash` | molhands | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 |
| `GLM-4-FlashX` | freeform | 1/4 | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 |
| `GLM-4-FlashX` | checked | 1/4 | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 |
| `GLM-4-FlashX` | rdkit_code | 0/4 | 1/4 | 1/4 | 0/4 | 1/4 | 0/4 | 0/4 |
| `GLM-4-FlashX` | rdkit_mcp | 4/4 | 4/4 | 3/4 | 2/4 | 3/4 | 3/4 | 3/4 |
| `GLM-4-FlashX` | molhands | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 |

## MolHands paired advantage

- `DeepSeek-V4.1-Flash`: freeform +72.9%, checked +70.0%, rdkit_code +40.0%, rdkit_mcp +47.1%.
- `Qwen3.8-Flash`: freeform +57.1%, checked +57.1%, rdkit_code +44.3%, rdkit_mcp +47.1%.
- `GLM-4-FlashX`: freeform +75.7%, checked +75.7%, rdkit_code +81.4%, rdkit_mcp +51.4%.
