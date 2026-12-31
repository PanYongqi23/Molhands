# MolHands paired model-edit experiment

Run: `MH-20261208T075155Z-model`

Model: `DeepSeek-V4.1-Flash`

Tasks: 54; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 18/54 | 33.3% | 12 | 24 | 0 | 0 | 54 | 88804 | ¥0.093964 |
| rdkit_mcp | 38/54 | 70.4% | 16 | 0 | 0 | 0 | 58 | 108794 | ¥0.111094 |
| molhands | 53/54 | 98.1% | 1 | 0 | 0 | 0 | 63 | 139970 | ¥0.143187 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | atom_edit | 6/12 | 50.0% | {"invalid": 3, "success": 6, "valid_but_wrong": 3} |
| freeform | bond_edit | 2/12 | 16.7% | {"invalid": 10, "success": 2} |
| freeform | fused_ring | 0/6 | 0.0% | {"invalid": 6} |
| freeform | multistep | 2/6 | 33.3% | {"invalid": 3, "success": 2, "valid_but_wrong": 1} |
| freeform | stereo_edit | 8/12 | 66.7% | {"success": 8, "valid_but_wrong": 4} |
| freeform | substructure_replace | 0/6 | 0.0% | {"invalid": 2, "valid_but_wrong": 4} |
| rdkit_mcp | atom_edit | 12/12 | 100.0% | {"success": 12} |
| rdkit_mcp | bond_edit | 12/12 | 100.0% | {"success": 12} |
| rdkit_mcp | fused_ring | 0/6 | 0.0% | {"valid_but_wrong": 6} |
| rdkit_mcp | multistep | 1/6 | 16.7% | {"success": 1, "valid_but_wrong": 5} |
| rdkit_mcp | stereo_edit | 8/12 | 66.7% | {"success": 8, "valid_but_wrong": 4} |
| rdkit_mcp | substructure_replace | 5/6 | 83.3% | {"success": 5, "valid_but_wrong": 1} |
| molhands | atom_edit | 12/12 | 100.0% | {"success": 12} |
| molhands | bond_edit | 12/12 | 100.0% | {"success": 12} |
| molhands | fused_ring | 6/6 | 100.0% | {"success": 6} |
| molhands | multistep | 5/6 | 83.3% | {"success": 5, "valid_but_wrong": 1} |
| molhands | stereo_edit | 12/12 | 100.0% | {"success": 12} |
| molhands | substructure_replace | 6/6 | 100.0% | {"success": 6} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| rdkit_mcp | 2 | 0 | 0 | 0 | N/A |
| molhands | 1 | 1 | 1 | 1 | 100.0% |

## Provenance

- Prompt version: `molhands-edit-model-v1.5`.
- Task-set SHA-256: `e1519ff8fb75b5cc896de4195e3b6042b1f506de010a0ee1b6fbcd5433ebb850`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
