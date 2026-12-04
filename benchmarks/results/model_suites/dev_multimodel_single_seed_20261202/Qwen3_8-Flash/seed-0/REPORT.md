# MolHands paired model-edit experiment

Run: `MH-20261202T083654Z-model`

Model: `Qwen3.8-Flash`

Tasks: 58; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 27/58 | 46.6% | 16 | 5 | 10 | 0 | 58 | 52287 | ¥0.055163 |
| checked | 26/58 | 44.8% | 16 | 6 | 10 | 0 | 69 | 68920 | ¥0.074044 |
| rdkit_code | 36/58 | 62.1% | 6 | 0 | 10 | 6 | 76 | 124570 | ¥0.168865 |
| rdkit_mcp | 36/58 | 62.1% | 7 | 11 | 0 | 4 | 94 | 102135 | ¥0.109156 |
| molhands | 56/58 | 96.6% | 0 | 0 | 2 | 0 | 72 | 103616 | ¥0.108391 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | atom_edit | 5/10 | 50.0% | {"invalid": 1, "success": 5, "valid_but_wrong": 4} |
| freeform | bond_edit | 8/10 | 80.0% | {"success": 8, "valid_but_wrong": 2} |
| freeform | fused_ring | 1/12 | 8.3% | {"invalid": 2, "success": 1, "valid_but_wrong": 9} |
| freeform | fused_search | 3/6 | 50.0% | {"invalid": 2, "success": 3, "valid_but_wrong": 1} |
| freeform | reject | 0/10 | 0.0% | {"rejection_mismatch": 9, "wrong_rejection": 1} |
| freeform | substructure_replace | 10/10 | 100.0% | {"success": 10} |
| checked | atom_edit | 5/10 | 50.0% | {"invalid": 2, "success": 5, "valid_but_wrong": 3} |
| checked | bond_edit | 8/10 | 80.0% | {"success": 8, "valid_but_wrong": 2} |
| checked | fused_ring | 1/12 | 8.3% | {"invalid": 2, "success": 1, "valid_but_wrong": 9} |
| checked | fused_search | 2/6 | 33.3% | {"invalid": 2, "success": 2, "valid_but_wrong": 2} |
| checked | reject | 0/10 | 0.0% | {"rejection_mismatch": 10} |
| checked | substructure_replace | 10/10 | 100.0% | {"success": 10} |
| rdkit_code | atom_edit | 10/10 | 100.0% | {"success": 10} |
| rdkit_code | bond_edit | 9/10 | 90.0% | {"success": 9, "valid_but_wrong": 1} |
| rdkit_code | fused_ring | 4/12 | 33.3% | {"failed": 5, "success": 4, "valid_but_wrong": 3} |
| rdkit_code | fused_search | 4/6 | 66.7% | {"success": 4, "valid_but_wrong": 2} |
| rdkit_code | reject | 0/10 | 0.0% | {"rejection_mismatch": 9, "wrong_rejection": 1} |
| rdkit_code | substructure_replace | 9/10 | 90.0% | {"failed": 1, "success": 9} |
| rdkit_mcp | atom_edit | 10/10 | 100.0% | {"success": 10} |
| rdkit_mcp | bond_edit | 10/10 | 100.0% | {"success": 10} |
| rdkit_mcp | fused_ring | 0/12 | 0.0% | {"invalid": 5, "valid_but_wrong": 7} |
| rdkit_mcp | fused_search | 0/6 | 0.0% | {"invalid": 6} |
| rdkit_mcp | reject | 6/10 | 60.0% | {"failed": 4, "success": 6} |
| rdkit_mcp | substructure_replace | 10/10 | 100.0% | {"success": 10} |
| molhands | atom_edit | 10/10 | 100.0% | {"success": 10} |
| molhands | bond_edit | 10/10 | 100.0% | {"success": 10} |
| molhands | fused_ring | 12/12 | 100.0% | {"success": 12} |
| molhands | fused_search | 6/6 | 100.0% | {"success": 6} |
| molhands | reject | 8/10 | 80.0% | {"rejection_mismatch": 2, "success": 8} |
| molhands | substructure_replace | 10/10 | 100.0% | {"success": 10} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| checked | 6 | 0 | 0 | 0 | N/A |
| rdkit_code | 7 | 4 | 0 | 0 | N/A |
| rdkit_mcp | 21 | 6 | 0 | 0 | N/A |
| molhands | 11 | 9 | 11 | 1 | 9.1% |

## Provenance

- Prompt version: `molhands-edit-model-v1.3`.
- Task-set SHA-256: `0fab783b359c2a7a36a17c402b664868ed756dd5fbb3d9598fa2df14ef56c5db`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
