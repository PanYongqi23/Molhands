# MolHands paired model-edit experiment

Run: `MH-20261218T012235Z-model`

Model: `DeepSeek-V4.1-Flash`

Tasks: 48; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 13/48 | 27.1% | 11 | 24 | 0 | 0 | 48 | 94852 | ¥0.099174 |
| rdkit_code | 39/48 | 81.2% | 5 | 3 | 0 | 1 | 60 | 127169 | ¥0.142123 |
| rdkit_mcp | 37/48 | 77.1% | 11 | 0 | 0 | 0 | 48 | 113890 | ¥0.116721 |
| molhands | 48/48 | 100.0% | 0 | 0 | 0 | 0 | 48 | 131874 | ¥0.134449 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | atom_edit | 8/16 | 50.0% | {"invalid": 4, "success": 8, "valid_but_wrong": 4} |
| freeform | bond_edit | 0/16 | 0.0% | {"invalid": 11, "valid_but_wrong": 5} |
| freeform | substructure_replace | 5/16 | 31.2% | {"invalid": 9, "success": 5, "valid_but_wrong": 2} |
| rdkit_code | atom_edit | 14/16 | 87.5% | {"failed": 1, "invalid": 1, "success": 14} |
| rdkit_code | bond_edit | 12/16 | 75.0% | {"invalid": 2, "success": 12, "valid_but_wrong": 2} |
| rdkit_code | substructure_replace | 13/16 | 81.2% | {"success": 13, "valid_but_wrong": 3} |
| rdkit_mcp | atom_edit | 12/16 | 75.0% | {"success": 12, "valid_but_wrong": 4} |
| rdkit_mcp | bond_edit | 11/16 | 68.8% | {"success": 11, "valid_but_wrong": 5} |
| rdkit_mcp | substructure_replace | 14/16 | 87.5% | {"success": 14, "valid_but_wrong": 2} |
| molhands | atom_edit | 16/16 | 100.0% | {"success": 16} |
| molhands | bond_edit | 16/16 | 100.0% | {"success": 16} |
| molhands | substructure_replace | 16/16 | 100.0% | {"success": 16} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| rdkit_code | 10 | 5 | 0 | 0 | N/A |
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
