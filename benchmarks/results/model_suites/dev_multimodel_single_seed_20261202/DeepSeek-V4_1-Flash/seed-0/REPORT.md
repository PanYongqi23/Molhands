# MolHands paired model-edit experiment

Run: `MH-20261202T083411Z-model`

Model: `DeepSeek-V4.1-Flash`

Tasks: 58; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 20/58 | 34.5% | 8 | 20 | 10 | 0 | 58 | 56587 | ¥0.060080 |
| checked | 19/58 | 32.8% | 5 | 24 | 10 | 0 | 61 | 61663 | ¥0.065340 |
| rdkit_code | 38/58 | 65.5% | 9 | 1 | 10 | 0 | 64 | 70357 | ¥0.084638 |
| rdkit_mcp | 36/58 | 62.1% | 12 | 6 | 0 | 4 | 96 | 115600 | ¥0.121890 |
| molhands | 58/58 | 100.0% | 0 | 0 | 0 | 0 | 69 | 104085 | ¥0.107705 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | atom_edit | 5/10 | 50.0% | {"invalid": 1, "success": 5, "valid_but_wrong": 4} |
| freeform | bond_edit | 3/10 | 30.0% | {"invalid": 5, "success": 3, "valid_but_wrong": 2} |
| freeform | fused_ring | 0/12 | 0.0% | {"invalid": 10, "valid_but_wrong": 2} |
| freeform | fused_search | 2/6 | 33.3% | {"invalid": 4, "success": 2} |
| freeform | reject | 0/10 | 0.0% | {"rejection_mismatch": 10} |
| freeform | substructure_replace | 10/10 | 100.0% | {"success": 10} |
| checked | atom_edit | 5/10 | 50.0% | {"invalid": 1, "success": 5, "valid_but_wrong": 4} |
| checked | bond_edit | 3/10 | 30.0% | {"invalid": 7, "success": 3} |
| checked | fused_ring | 0/12 | 0.0% | {"invalid": 11, "valid_but_wrong": 1} |
| checked | fused_search | 1/6 | 16.7% | {"invalid": 5, "success": 1} |
| checked | reject | 0/10 | 0.0% | {"rejection_mismatch": 10} |
| checked | substructure_replace | 10/10 | 100.0% | {"success": 10} |
| rdkit_code | atom_edit | 10/10 | 100.0% | {"success": 10} |
| rdkit_code | bond_edit | 10/10 | 100.0% | {"success": 10} |
| rdkit_code | fused_ring | 5/12 | 41.7% | {"success": 5, "valid_but_wrong": 7} |
| rdkit_code | fused_search | 3/6 | 50.0% | {"invalid": 1, "success": 3, "valid_but_wrong": 2} |
| rdkit_code | reject | 0/10 | 0.0% | {"rejection_mismatch": 10} |
| rdkit_code | substructure_replace | 10/10 | 100.0% | {"success": 10} |
| rdkit_mcp | atom_edit | 10/10 | 100.0% | {"success": 10} |
| rdkit_mcp | bond_edit | 10/10 | 100.0% | {"success": 10} |
| rdkit_mcp | fused_ring | 0/12 | 0.0% | {"valid_but_wrong": 12} |
| rdkit_mcp | fused_search | 0/6 | 0.0% | {"invalid": 6} |
| rdkit_mcp | reject | 6/10 | 60.0% | {"failed": 4, "success": 6} |
| rdkit_mcp | substructure_replace | 10/10 | 100.0% | {"success": 10} |
| molhands | atom_edit | 10/10 | 100.0% | {"success": 10} |
| molhands | bond_edit | 10/10 | 100.0% | {"success": 10} |
| molhands | fused_ring | 12/12 | 100.0% | {"success": 12} |
| molhands | fused_search | 6/6 | 100.0% | {"success": 6} |
| molhands | reject | 10/10 | 100.0% | {"success": 10} |
| molhands | substructure_replace | 10/10 | 100.0% | {"success": 10} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| checked | 2 | 0 | 0 | 0 | N/A |
| rdkit_code | 3 | 0 | 0 | 0 | N/A |
| rdkit_mcp | 28 | 6 | 0 | 0 | N/A |
| molhands | 10 | 10 | 10 | 0 | 0.0% |

## Provenance

- Prompt version: `molhands-edit-model-v1.3`.
- Task-set SHA-256: `0fab783b359c2a7a36a17c402b664868ed756dd5fbb3d9598fa2df14ef56c5db`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
