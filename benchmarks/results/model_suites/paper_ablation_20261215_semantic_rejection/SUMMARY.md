# MolHands multi-model holdout suite

Models: `DeepSeek-V4.1-Flash`, `Qwen3.8-Flash`, `GLM-4-FlashX`; seeds: [0, 1, 2]; tasks: 70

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
| `DeepSeek-V4.1-Flash` | freeform | 80/210 (38.1%) | 38.1% | 2.2% | 22 | 107 | 1 | 210 | 394743 | ¥0.413292 |
| `DeepSeek-V4.1-Flash` | checked | 86/210 (41.0%) | 41.0% | 0.8% | 11 | 113 | 0 | 219 | 432596 | ¥0.452598 |
| `DeepSeek-V4.1-Flash` | rdkit_code | 147/210 (70.0%) | 70.0% | 2.9% | 44 | 13 | 4 | 237 | 487382 | ¥0.555392 |
| `DeepSeek-V4.1-Flash` | rdkit_mcp | 106/210 (50.5%) | 50.5% | 3.3% | 88 | 2 | 14 | 260 | 542478 | ¥0.553800 |
| `DeepSeek-V4.1-Flash` | molhands_no_lineage | 210/210 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 303 | 696808 | ¥0.706894 |
| `DeepSeek-V4.1-Flash` | molhands_unguarded | 206/210 (98.1%) | 98.1% | 1.6% | 4 | 0 | 0 | 303 | 722525 | ¥0.737750 |
| `DeepSeek-V4.1-Flash` | molhands | 208/210 (99.0%) | 99.0% | 1.6% | 2 | 0 | 0 | 303 | 711130 | ¥0.726301 |
| `Qwen3.8-Flash` | freeform | 116/210 (55.2%) | 55.2% | 3.3% | 57 | 30 | 5 | 217 | 414415 | ¥0.450127 |
| `Qwen3.8-Flash` | checked | 120/210 (57.1%) | 57.1% | 1.4% | 47 | 40 | 3 | 258 | 489589 | ¥0.525226 |
| `Qwen3.8-Flash` | rdkit_code | 162/210 (77.1%) | 77.1% | 1.4% | 16 | 1 | 3 | 285 | 719255 | ¥0.919340 |
| `Qwen3.8-Flash` | rdkit_mcp | 119/210 (56.7%) | 56.7% | 0.8% | 72 | 11 | 6 | 313 | 625993 | ¥0.642035 |
| `Qwen3.8-Flash` | molhands_no_lineage | 210/210 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 311 | 695588 | ¥0.708815 |
| `Qwen3.8-Flash` | molhands_unguarded | 210/210 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 308 | 710847 | ¥0.731617 |
| `Qwen3.8-Flash` | molhands | 210/210 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 315 | 727889 | ¥0.749345 |
| `GLM-4-FlashX` | freeform | 54/210 (25.7%) | 25.7% | 0.0% | 111 | 42 | 3 | 210 | 376012 | ¥0.389483 |
| `GLM-4-FlashX` | checked | 57/210 (27.1%) | 27.1% | 0.0% | 58 | 95 | 0 | 296 | 550400 | ¥0.566939 |
| `GLM-4-FlashX` | rdkit_code | 32/210 (15.2%) | 15.2% | 1.6% | 2 | 138 | 3 | 460 | 885088 | ¥0.960915 |
| `GLM-4-FlashX` | rdkit_mcp | 76/210 (36.2%) | 36.2% | 0.8% | 100 | 18 | 12 | 289 | 609675 | N/A |
| `GLM-4-FlashX` | molhands_no_lineage | 180/210 (85.7%) | 85.7% | 0.0% | 3 | 3 | 0 | 351 | 737133 | ¥0.749316 |
| `GLM-4-FlashX` | molhands_unguarded | 177/210 (84.3%) | 84.3% | 0.0% | 0 | 0 | 0 | 361 | 785994 | ¥0.805766 |
| `GLM-4-FlashX` | molhands | 179/210 (85.2%) | 85.2% | 0.8% | 0 | 0 | 0 | 358 | 769195 | ¥0.788785 |

## Real-molecule domains

| model | arm | electrolyte | lipid | natural_product | nfa | peptide | sugar | tadf |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | freeform | 7/12 | 7/12 | 3/12 | 6/12 | 7/12 | 8/12 | 5/12 |
| `DeepSeek-V4.1-Flash` | checked | 7/12 | 6/12 | 3/12 | 6/12 | 7/12 | 9/12 | 6/12 |
| `DeepSeek-V4.1-Flash` | rdkit_code | 10/12 | 12/12 | 12/12 | 4/12 | 11/12 | 12/12 | 9/12 |
| `DeepSeek-V4.1-Flash` | rdkit_mcp | 11/12 | 10/12 | 12/12 | 9/12 | 9/12 | 10/12 | 7/12 |
| `DeepSeek-V4.1-Flash` | molhands_no_lineage | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| `DeepSeek-V4.1-Flash` | molhands_unguarded | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| `DeepSeek-V4.1-Flash` | molhands | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| `Qwen3.8-Flash` | freeform | 11/12 | 11/12 | 9/12 | 9/12 | 9/12 | 11/12 | 6/12 |
| `Qwen3.8-Flash` | checked | 10/12 | 10/12 | 9/12 | 10/12 | 9/12 | 12/12 | 6/12 |
| `Qwen3.8-Flash` | rdkit_code | 12/12 | 12/12 | 12/12 | 9/12 | 10/12 | 12/12 | 9/12 |
| `Qwen3.8-Flash` | rdkit_mcp | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| `Qwen3.8-Flash` | molhands_no_lineage | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| `Qwen3.8-Flash` | molhands_unguarded | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| `Qwen3.8-Flash` | molhands | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| `GLM-4-FlashX` | freeform | 6/12 | 3/12 | 3/12 | 3/12 | 3/12 | 3/12 | 3/12 |
| `GLM-4-FlashX` | checked | 6/12 | 3/12 | 3/12 | 3/12 | 3/12 | 3/12 | 3/12 |
| `GLM-4-FlashX` | rdkit_code | 1/12 | 6/12 | 3/12 | 1/12 | 4/12 | 3/12 | 3/12 |
| `GLM-4-FlashX` | rdkit_mcp | 12/12 | 12/12 | 9/12 | 6/12 | 9/12 | 9/12 | 10/12 |
| `GLM-4-FlashX` | molhands_no_lineage | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| `GLM-4-FlashX` | molhands_unguarded | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| `GLM-4-FlashX` | molhands | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 |

## MolHands paired advantage

- `DeepSeek-V4.1-Flash`: freeform +61.0%, checked +58.1%, rdkit_code +29.0%, rdkit_mcp +48.6%, molhands_no_lineage -1.0%, molhands_unguarded +1.0%.
- `Qwen3.8-Flash`: freeform +44.8%, checked +42.9%, rdkit_code +22.9%, rdkit_mcp +43.3%, molhands_no_lineage +0.0%, molhands_unguarded +0.0%.
- `GLM-4-FlashX`: freeform +59.5%, checked +58.1%, rdkit_code +70.0%, rdkit_mcp +49.0%, molhands_no_lineage -0.5%, molhands_unguarded +1.0%.
