# MolHands multi-model holdout suite

Models: `DeepSeek-V4.1-Flash`, `Qwen3.8-Flash`, `GLM-4-FlashX`; seeds: [0, 1, 2]; tasks: 90

Task-set SHA-256: `314750eb01e841d5a43800ea30579c432d504c696cca1522b62d2526b8d452b9`

## Task coverage

| family | tasks |
| --- | ---: |
| atom_edit | 16 |
| bond_edit | 16 |
| fused_ring | 18 |
| multistep | 24 |
| substructure_replace | 16 |

Interpret this suite only over the families listed above. A local-edit split is not an overall capability ranking against a chemistry MCP surface that may expose different operations.

## Overall

| model | arm | pooled success | seed mean | seed stdev | valid but wrong | invalid | rejection errors | calls | tokens | cost |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | typed_tools | 270/270 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 558 | 1212495 | ¥1.231114 |
| `DeepSeek-V4.1-Flash` | molhands | 240/270 (88.9%) | 88.9% | 2.2% | 30 | 0 | 0 | 558 | 1268247 | ¥1.297699 |
| `Qwen3.8-Flash` | typed_tools | 270/270 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 558 | 1154199 | ¥1.178643 |
| `Qwen3.8-Flash` | molhands | 270/270 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 558 | 1235165 | ¥1.274477 |
| `GLM-4-FlashX` | typed_tools | 195/270 (72.2%) | 72.2% | 0.0% | 3 | 0 | 0 | 486 | 1003167 | ¥0.100317 |
| `GLM-4-FlashX` | molhands | 165/270 (61.1%) | 61.1% | 0.0% | 33 | 0 | 0 | 488 | 1036013 | ¥0.103601 |

## Real-molecule domains

| model | arm | electrolyte | lipid | natural_product | nfa | peptide | sugar | tadf |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | typed_tools | 36/36 | 33/33 | 18/18 | 18/18 | 24/24 | 6/6 | 9/9 |
| `DeepSeek-V4.1-Flash` | molhands | 36/36 | 33/33 | 18/18 | 18/18 | 24/24 | 6/6 | 9/9 |
| `Qwen3.8-Flash` | typed_tools | 36/36 | 33/33 | 18/18 | 18/18 | 24/24 | 6/6 | 9/9 |
| `Qwen3.8-Flash` | molhands | 36/36 | 33/33 | 18/18 | 18/18 | 24/24 | 6/6 | 9/9 |
| `GLM-4-FlashX` | typed_tools | 36/36 | 33/33 | 18/18 | 18/18 | 24/24 | 3/6 | 9/9 |
| `GLM-4-FlashX` | molhands | 27/36 | 27/33 | 14/18 | 15/18 | 19/24 | 3/6 | 6/9 |

## MolHands paired advantage

- `DeepSeek-V4.1-Flash`: typed_tools -11.1%.
- `Qwen3.8-Flash`: typed_tools +0.0%.
- `GLM-4-FlashX`: typed_tools -11.1%.
