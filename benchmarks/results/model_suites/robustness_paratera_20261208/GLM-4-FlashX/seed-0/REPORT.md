# MolHands paired model-edit experiment

Run: `MH-20261208T075316Z-model`

Model: `GLM-4-FlashX`

Tasks: 54; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 2/54 | 3.7% | 47 | 5 | 0 | 0 | 54 | 84836 | ¥0.008484 |
| rdkit_mcp | 30/54 | 55.6% | 15 | 9 | 0 | 0 | 74 | 150636 | ¥0.015064 |
| molhands | 51/54 | 94.4% | 0 | 0 | 0 | 3 | 67 | 141097 | ¥0.014110 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | atom_edit | 0/12 | 0.0% | {"valid_but_wrong": 12} |
| freeform | bond_edit | 0/12 | 0.0% | {"invalid": 1, "valid_but_wrong": 11} |
| freeform | fused_ring | 0/6 | 0.0% | {"valid_but_wrong": 6} |
| freeform | multistep | 0/6 | 0.0% | {"invalid": 1, "valid_but_wrong": 5} |
| freeform | stereo_edit | 0/12 | 0.0% | {"valid_but_wrong": 12} |
| freeform | substructure_replace | 2/6 | 33.3% | {"invalid": 3, "success": 2, "valid_but_wrong": 1} |
| rdkit_mcp | atom_edit | 12/12 | 100.0% | {"success": 12} |
| rdkit_mcp | bond_edit | 12/12 | 100.0% | {"success": 12} |
| rdkit_mcp | fused_ring | 0/6 | 0.0% | {"valid_but_wrong": 6} |
| rdkit_mcp | multistep | 0/6 | 0.0% | {"valid_but_wrong": 6} |
| rdkit_mcp | stereo_edit | 0/12 | 0.0% | {"invalid": 9, "valid_but_wrong": 3} |
| rdkit_mcp | substructure_replace | 6/6 | 100.0% | {"success": 6} |
| molhands | atom_edit | 12/12 | 100.0% | {"success": 12} |
| molhands | bond_edit | 12/12 | 100.0% | {"success": 12} |
| molhands | fused_ring | 6/6 | 100.0% | {"success": 6} |
| molhands | multistep | 3/6 | 50.0% | {"failed": 3, "success": 3} |
| molhands | stereo_edit | 12/12 | 100.0% | {"success": 12} |
| molhands | substructure_replace | 6/6 | 100.0% | {"success": 6} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| rdkit_mcp | 12 | 0 | 0 | 0 | N/A |
| molhands | 3 | 0 | 3 | 0 | 0.0% |

## Provenance

- Prompt version: `molhands-edit-model-v1.5`.
- Task-set SHA-256: `e1519ff8fb75b5cc896de4195e3b6042b1f506de010a0ee1b6fbcd5433ebb850`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
