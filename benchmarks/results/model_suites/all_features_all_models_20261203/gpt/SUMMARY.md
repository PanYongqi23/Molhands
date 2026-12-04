# MolHands multi-model holdout suite

Models: `gpt-5.6-luna`, `gpt-5.5`; seeds: [0]; tasks: 70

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
| `gpt-5.6-luna` | freeform | 47/70 (67.1%) | 67.1% | 0.0% | 3 | 13 | 7 | 70 | 165490 | N/A |
| `gpt-5.6-luna` | checked | 50/70 (71.4%) | 71.4% | 0.0% | 7 | 7 | 6 | 76 | 184143 | N/A |
| `gpt-5.6-luna` | rdkit_code | 45/70 (64.3%) | 64.3% | 0.0% | 10 | 2 | 11 | 73 | 176701 | N/A |
| `gpt-5.6-luna` | rdkit_mcp | 48/70 (68.6%) | 68.6% | 0.0% | 16 | 0 | 5 | 83 | 224630 | N/A |
| `gpt-5.6-luna` | molhands | 67/70 (95.7%) | 95.7% | 0.0% | 3 | 0 | 0 | 102 | 248459 | N/A |
| `gpt-5.5` | freeform | 51/70 (72.9%) | 72.9% | 0.0% | 6 | 7 | 6 | 70 | 163027 | N/A |
| `gpt-5.5` | checked | 49/70 (70.0%) | 70.0% | 0.0% | 7 | 5 | 7 | 71 | 160036 | N/A |
| `gpt-5.5` | rdkit_code | 51/70 (72.9%) | 72.9% | 0.0% | 4 | 2 | 10 | 74 | 182453 | N/A |
| `gpt-5.5` | rdkit_mcp | 42/70 (60.0%) | 60.0% | 0.0% | 23 | 1 | 4 | 88 | 240593 | N/A |
| `gpt-5.5` | molhands | 69/70 (98.6%) | 98.6% | 0.0% | 1 | 0 | 0 | 101 | 245485 | N/A |

## Real-molecule domains

| model | arm | electrolyte | lipid | natural_product | nfa | peptide | sugar | tadf |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `gpt-5.6-luna` | freeform | 4/4 | 3/4 | 3/4 | 4/4 | 3/4 | 3/4 | 3/4 |
| `gpt-5.6-luna` | checked | 4/4 | 3/4 | 4/4 | 4/4 | 4/4 | 3/4 | 3/4 |
| `gpt-5.6-luna` | rdkit_code | 4/4 | 3/4 | 3/4 | 3/4 | 3/4 | 2/4 | 2/4 |
| `gpt-5.6-luna` | rdkit_mcp | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 |
| `gpt-5.6-luna` | molhands | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 |
| `gpt-5.5` | freeform | 4/4 | 3/4 | 4/4 | 4/4 | 4/4 | 3/4 | 3/4 |
| `gpt-5.5` | checked | 4/4 | 3/4 | 3/4 | 3/4 | 4/4 | 3/4 | 2/4 |
| `gpt-5.5` | rdkit_code | 4/4 | 3/4 | 3/4 | 3/4 | 3/4 | 2/4 | 3/4 |
| `gpt-5.5` | rdkit_mcp | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 |
| `gpt-5.5` | molhands | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 |

## MolHands paired advantage

- `gpt-5.6-luna`: freeform +28.6%, checked +24.3%, rdkit_code +31.4%, rdkit_mcp +27.1%.
- `gpt-5.5`: freeform +25.7%, checked +28.6%, rdkit_code +25.7%, rdkit_mcp +38.6%.
