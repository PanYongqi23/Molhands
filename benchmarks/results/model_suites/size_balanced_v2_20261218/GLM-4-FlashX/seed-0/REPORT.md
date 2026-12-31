# MolHands paired model-edit experiment

Run: `MH-20261218T012522Z-model`

Model: `GLM-4-FlashX`

Tasks: 48; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 4/48 | 8.3% | 41 | 3 | 0 | 0 | 48 | 92702 | ¥0.009270 |
| rdkit_code | 9/48 | 18.8% | 1 | 35 | 0 | 3 | 91 | 186704 | ¥0.018670 |
| rdkit_mcp | 41/48 | 85.4% | 6 | 1 | 0 | 0 | 54 | 126874 | ¥0.012687 |
| molhands | 38/48 | 79.2% | 10 | 0 | 0 | 0 | 48 | 127731 | ¥0.012773 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | atom_edit | 2/16 | 12.5% | {"success": 2, "valid_but_wrong": 14} |
| freeform | bond_edit | 0/16 | 0.0% | {"invalid": 1, "valid_but_wrong": 15} |
| freeform | substructure_replace | 2/16 | 12.5% | {"invalid": 2, "success": 2, "valid_but_wrong": 12} |
| rdkit_code | atom_edit | 1/16 | 6.2% | {"failed": 2, "invalid": 12, "success": 1, "valid_but_wrong": 1} |
| rdkit_code | bond_edit | 8/16 | 50.0% | {"invalid": 8, "success": 8} |
| rdkit_code | substructure_replace | 0/16 | 0.0% | {"failed": 1, "invalid": 15} |
| rdkit_mcp | atom_edit | 16/16 | 100.0% | {"success": 16} |
| rdkit_mcp | bond_edit | 13/16 | 81.2% | {"invalid": 1, "success": 13, "valid_but_wrong": 2} |
| rdkit_mcp | substructure_replace | 12/16 | 75.0% | {"success": 12, "valid_but_wrong": 4} |
| molhands | atom_edit | 16/16 | 100.0% | {"success": 16} |
| molhands | bond_edit | 16/16 | 100.0% | {"success": 16} |
| molhands | substructure_replace | 6/16 | 37.5% | {"success": 6, "valid_but_wrong": 10} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| rdkit_code | 39 | 0 | 0 | 0 | N/A |
| rdkit_mcp | 5 | 2 | 0 | 0 | N/A |
| molhands | 0 | 0 | 0 | 0 | N/A |

## Provenance

- Prompt version: `molhands-edit-model-v1.6`.
- Task-set SHA-256: `581cddeb1724e83514f977d892e43a1c337a4429288f970496e09a705c6d46d8`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
