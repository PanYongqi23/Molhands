# MolHands multi-model holdout suite

Models: `gpt-6.2-sol`; seeds: [0, 1, 2]; tasks: 3

Task-set SHA-256: `7dfc962013c719ec04ba0411cfc02645033747aaf9153df3bfdbf3b651eb775c`

## Task coverage

| family | tasks |
| --- | ---: |
| stereo_edit | 1 |
| substructure_replace | 2 |

Interpret this suite only over the families listed above. A local-edit split is not an overall capability ranking against a chemistry MCP surface that may expose different operations.

## Overall

| model | arm | pooled success | seed mean | seed stdev | valid but wrong | invalid | rejection errors | calls | tokens | cost |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `gpt-6.2-sol` | freeform | 9/9 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 9 | 30935 | N/A |
| `gpt-6.2-sol` | rdkit_mcp | 9/9 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 9 | 33123 | N/A |
| `gpt-6.2-sol` | molhands | 9/9 (100.0%) | 100.0% | 0.0% | 0 | 0 | 0 | 9 | 35784 | N/A |

## MolHands paired advantage

- `gpt-6.2-sol`: freeform +0.0%, rdkit_mcp +0.0%.
