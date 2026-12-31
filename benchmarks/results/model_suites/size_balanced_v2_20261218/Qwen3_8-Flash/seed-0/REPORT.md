# MolHands paired model-edit experiment

Run: `MH-20261218T012402Z-model`

Model: `Qwen3.8-Flash`

Tasks: 48; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 30/48 | 62.5% | 16 | 2 | 0 | 0 | 48 | 92375 | ¥0.097772 |
| rdkit_code | 44/48 | 91.7% | 4 | 0 | 0 | 0 | 57 | 150967 | ¥0.187155 |
| rdkit_mcp | 48/48 | 100.0% | 0 | 0 | 0 | 0 | 48 | 110159 | ¥0.113498 |
| molhands | 48/48 | 100.0% | 0 | 0 | 0 | 0 | 48 | 127860 | ¥0.131490 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | atom_edit | 12/16 | 75.0% | {"success": 12, "valid_but_wrong": 4} |
| freeform | bond_edit | 8/16 | 50.0% | {"success": 8, "valid_but_wrong": 8} |
| freeform | substructure_replace | 10/16 | 62.5% | {"invalid": 2, "success": 10, "valid_but_wrong": 4} |
| rdkit_code | atom_edit | 16/16 | 100.0% | {"success": 16} |
| rdkit_code | bond_edit | 14/16 | 87.5% | {"success": 14, "valid_but_wrong": 2} |
| rdkit_code | substructure_replace | 14/16 | 87.5% | {"success": 14, "valid_but_wrong": 2} |
| rdkit_mcp | atom_edit | 16/16 | 100.0% | {"success": 16} |
| rdkit_mcp | bond_edit | 16/16 | 100.0% | {"success": 16} |
| rdkit_mcp | substructure_replace | 16/16 | 100.0% | {"success": 16} |
| molhands | atom_edit | 16/16 | 100.0% | {"success": 16} |
| molhands | bond_edit | 16/16 | 100.0% | {"success": 16} |
| molhands | substructure_replace | 16/16 | 100.0% | {"success": 16} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| rdkit_code | 3 | 2 | 0 | 0 | N/A |
| rdkit_mcp | 0 | 0 | 0 | 0 | N/A |
| molhands | 0 | 0 | 0 | 0 | N/A |

## Provenance

- Prompt version: `molhands-edit-model-v1.6`.
- Task-set SHA-256: `581cddeb1724e83514f977d892e43a1c337a4429288f970496e09a705c6d46d8`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
