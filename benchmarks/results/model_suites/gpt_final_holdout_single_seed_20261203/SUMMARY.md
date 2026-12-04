# MolHands multi-model holdout suite

Models: `gpt-5.6-luna`; seeds: [0]; tasks: 28

Task-set SHA-256: `6904525e39499a2797d639d0c50a11bf38d2c9f06a0a1424da34e61b4071d619`

## Task coverage

| family | tasks |
| --- | ---: |
| atom_edit | 7 |
| bond_edit | 7 |
| reject | 7 |
| substructure_replace | 7 |

Interpret this suite only over the families listed above. A local-edit split is not an overall capability ranking against a chemistry MCP surface that may expose different operations.

## Overall

| model | arm | pooled success | seed mean | seed stdev | valid but wrong | invalid | rejection errors | calls | tokens | cost |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `gpt-5.6-luna` | freeform | 24/28 (85.7%) | 85.7% | 0.0% | 0 | 2 | 2 | 28 | 67157 | N/A |
| `gpt-5.6-luna` | checked | 25/28 (89.3%) | 89.3% | 0.0% | 0 | 2 | 1 | 29 | 71481 | N/A |
| `gpt-5.6-luna` | rdkit_code | 22/28 (78.6%) | 78.6% | 0.0% | 0 | 1 | 5 | 29 | 76281 | N/A |
| `gpt-5.6-luna` | rdkit_mcp | 28/28 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 35 | 87823 | N/A |
| `gpt-5.6-luna` | molhands | 28/28 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 35 | 99304 | N/A |

## Real-molecule domains

| model | arm | electrolyte | lipid | natural_product | nfa | peptide | sugar | tadf |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `gpt-5.6-luna` | freeform | 4/4 | 3/4 | 4/4 | 4/4 | 4/4 | 3/4 | 2/4 |
| `gpt-5.6-luna` | checked | 4/4 | 3/4 | 4/4 | 4/4 | 4/4 | 3/4 | 3/4 |
| `gpt-5.6-luna` | rdkit_code | 4/4 | 3/4 | 4/4 | 3/4 | 3/4 | 2/4 | 3/4 |
| `gpt-5.6-luna` | rdkit_mcp | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 |
| `gpt-5.6-luna` | molhands | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 |

## MolHands paired advantage

- `gpt-5.6-luna`: freeform +14.3%, checked +10.7%, rdkit_code +21.4%, rdkit_mcp +0.0%.
