# MolHands paired model-edit experiment

Run: `MH-20261202T083849Z-model`

Model: `GLM-4-FlashX`

Tasks: 58; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 12/58 | 20.7% | 22 | 14 | 10 | 0 | 58 | 53705 | ¥0.005371 |
| checked | 11/58 | 19.0% | 15 | 22 | 10 | 0 | 80 | 78023 | ¥0.007802 |
| rdkit_code | 5/58 | 8.6% | 2 | 34 | 9 | 8 | 112 | 121433 | ¥0.012143 |
| rdkit_mcp | 36/58 | 62.1% | 6 | 12 | 2 | 2 | 92 | 96595 | ¥0.009660 |
| molhands | 45/58 | 77.6% | 0 | 7 | 6 | 0 | 75 | 110638 | ¥0.011064 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | atom_edit | 4/10 | 40.0% | {"success": 4, "valid_but_wrong": 6} |
| freeform | bond_edit | 3/10 | 30.0% | {"success": 3, "valid_but_wrong": 7} |
| freeform | fused_ring | 0/12 | 0.0% | {"invalid": 8, "valid_but_wrong": 4} |
| freeform | fused_search | 0/6 | 0.0% | {"invalid": 4, "valid_but_wrong": 2} |
| freeform | reject | 0/10 | 0.0% | {"rejection_mismatch": 10} |
| freeform | substructure_replace | 5/10 | 50.0% | {"invalid": 2, "success": 5, "valid_but_wrong": 3} |
| checked | atom_edit | 3/10 | 30.0% | {"invalid": 5, "success": 3, "valid_but_wrong": 2} |
| checked | bond_edit | 3/10 | 30.0% | {"invalid": 3, "success": 3, "valid_but_wrong": 4} |
| checked | fused_ring | 0/12 | 0.0% | {"invalid": 9, "valid_but_wrong": 3} |
| checked | fused_search | 0/6 | 0.0% | {"invalid": 3, "valid_but_wrong": 3} |
| checked | reject | 0/10 | 0.0% | {"rejection_mismatch": 10} |
| checked | substructure_replace | 5/10 | 50.0% | {"invalid": 2, "success": 5, "valid_but_wrong": 3} |
| rdkit_code | atom_edit | 0/10 | 0.0% | {"failed": 2, "invalid": 8} |
| rdkit_code | bond_edit | 5/10 | 50.0% | {"invalid": 4, "success": 5, "valid_but_wrong": 1} |
| rdkit_code | fused_ring | 0/12 | 0.0% | {"failed": 3, "invalid": 9} |
| rdkit_code | fused_search | 0/6 | 0.0% | {"invalid": 6} |
| rdkit_code | reject | 0/10 | 0.0% | {"failed": 1, "rejection_mismatch": 7, "wrong_rejection": 2} |
| rdkit_code | substructure_replace | 0/10 | 0.0% | {"failed": 2, "invalid": 7, "valid_but_wrong": 1} |
| rdkit_mcp | atom_edit | 10/10 | 100.0% | {"success": 10} |
| rdkit_mcp | bond_edit | 10/10 | 100.0% | {"success": 10} |
| rdkit_mcp | fused_ring | 0/12 | 0.0% | {"invalid": 6, "valid_but_wrong": 6} |
| rdkit_mcp | fused_search | 0/6 | 0.0% | {"invalid": 6} |
| rdkit_mcp | reject | 6/10 | 60.0% | {"failed": 2, "rejection_mismatch": 1, "success": 6, "wrong_rejection": 1} |
| rdkit_mcp | substructure_replace | 10/10 | 100.0% | {"success": 10} |
| molhands | atom_edit | 10/10 | 100.0% | {"success": 10} |
| molhands | bond_edit | 10/10 | 100.0% | {"success": 10} |
| molhands | fused_ring | 11/12 | 91.7% | {"invalid": 1, "success": 11} |
| molhands | fused_search | 0/6 | 0.0% | {"invalid": 6} |
| molhands | reject | 4/10 | 40.0% | {"rejection_mismatch": 6, "success": 4} |
| molhands | substructure_replace | 10/10 | 100.0% | {"success": 10} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| checked | 22 | 0 | 0 | 0 | N/A |
| rdkit_code | 44 | 0 | 0 | 0 | N/A |
| rdkit_mcp | 23 | 6 | 0 | 0 | N/A |
| molhands | 17 | 4 | 17 | 0 | 0.0% |

## Provenance

- Prompt version: `molhands-edit-model-v1.3`.
- Task-set SHA-256: `0fab783b359c2a7a36a17c402b664868ed756dd5fbb3d9598fa2df14ef56c5db`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
