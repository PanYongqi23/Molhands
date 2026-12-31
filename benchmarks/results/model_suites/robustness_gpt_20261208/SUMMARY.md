# MolHands multi-model holdout suite

Models: `gpt-5.6-luna`, `gpt-5.5`; seeds: [0]; tasks: 54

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
| `gpt-5.6-luna` | freeform | 36/54 (66.7%) | 66.7% | 0.0% | 6 | 12 | 0 | 54 | 118682 | N/A |
| `gpt-5.6-luna` | rdkit_mcp | 48/54 (88.9%) | 88.9% | 0.0% | 6 | 0 | 0 | 54 | 122370 | N/A |
| `gpt-5.6-luna` | molhands | 53/54 (98.1%) | 98.1% | 0.0% | 0 | 0 | 0 | 64 | 148035 | N/A |
| `gpt-5.5` | freeform | 37/54 (68.5%) | 68.5% | 0.0% | 6 | 11 | 0 | 54 | 110391 | N/A |
| `gpt-5.5` | rdkit_mcp | 47/54 (87.0%) | 87.0% | 0.0% | 7 | 0 | 0 | 56 | 128115 | N/A |
| `gpt-5.5` | molhands | 54/54 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 62 | 142331 | N/A |

## Real-molecule domains

| model | arm | electrolyte | nfa | peptide | sugar | tadf |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `gpt-5.6-luna` | freeform | 8/10 | 4/6 | 3/4 | 0/4 | 6/6 |
| `gpt-5.6-luna` | rdkit_mcp | 10/10 | 6/6 | 4/4 | 4/4 | 6/6 |
| `gpt-5.6-luna` | molhands | 10/10 | 6/6 | 4/4 | 4/4 | 6/6 |
| `gpt-5.5` | freeform | 7/10 | 5/6 | 4/4 | 0/4 | 6/6 |
| `gpt-5.5` | rdkit_mcp | 10/10 | 6/6 | 4/4 | 4/4 | 6/6 |
| `gpt-5.5` | molhands | 10/10 | 6/6 | 4/4 | 4/4 | 6/6 |

## MolHands paired advantage

- `gpt-5.6-luna`: freeform +31.5%, rdkit_mcp +9.3%.
- `gpt-5.5`: freeform +31.5%, rdkit_mcp +13.0%.
