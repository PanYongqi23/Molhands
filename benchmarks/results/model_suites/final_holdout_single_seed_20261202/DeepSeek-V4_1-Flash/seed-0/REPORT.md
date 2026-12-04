# MolHands paired model-edit experiment

Run: `MH-20261202T081751Z-model`

Model: `DeepSeek-V4.1-Flash`

Tasks: 28; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 10/28 | 35.7% | 7 | 7 | 4 | 0 | 28 | 55675 | N/A |
| checked | 10/28 | 35.7% | 4 | 10 | 4 | 0 | 31 | 65768 | N/A |
| rdkit_code | 21/28 | 75.0% | 2 | 2 | 3 | 0 | 33 | 69527 | N/A |
| rdkit_mcp | 27/28 | 96.4% | 1 | 0 | 0 | 0 | 35 | 72970 | N/A |
| molhands | 27/28 | 96.4% | 1 | 0 | 0 | 0 | 35 | 79778 | N/A |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | atom_edit | 4/7 | 57.1% | {"invalid": 2, "success": 4, "valid_but_wrong": 1} |
| freeform | bond_edit | 1/7 | 14.3% | {"invalid": 4, "success": 1, "valid_but_wrong": 2} |
| freeform | reject | 3/7 | 42.9% | {"rejection_mismatch": 4, "success": 3} |
| freeform | substructure_replace | 2/7 | 28.6% | {"invalid": 1, "success": 2, "valid_but_wrong": 4} |
| checked | atom_edit | 4/7 | 57.1% | {"invalid": 2, "success": 4, "valid_but_wrong": 1} |
| checked | bond_edit | 0/7 | 0.0% | {"invalid": 5, "valid_but_wrong": 2} |
| checked | reject | 3/7 | 42.9% | {"rejection_mismatch": 4, "success": 3} |
| checked | substructure_replace | 3/7 | 42.9% | {"invalid": 3, "success": 3, "valid_but_wrong": 1} |
| rdkit_code | atom_edit | 6/7 | 85.7% | {"success": 6, "valid_but_wrong": 1} |
| rdkit_code | bond_edit | 4/7 | 57.1% | {"invalid": 2, "success": 4, "valid_but_wrong": 1} |
| rdkit_code | reject | 4/7 | 57.1% | {"rejection_mismatch": 3, "success": 4} |
| rdkit_code | substructure_replace | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | atom_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | bond_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | reject | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | substructure_replace | 6/7 | 85.7% | {"success": 6, "valid_but_wrong": 1} |
| molhands | atom_edit | 7/7 | 100.0% | {"success": 7} |
| molhands | bond_edit | 7/7 | 100.0% | {"success": 7} |
| molhands | reject | 7/7 | 100.0% | {"success": 7} |
| molhands | substructure_replace | 6/7 | 85.7% | {"success": 6, "valid_but_wrong": 1} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| checked | 3 | 0 | 0 | 0 | N/A |
| rdkit_code | 4 | 2 | 0 | 0 | N/A |
| rdkit_mcp | 7 | 7 | 0 | 0 | N/A |
| molhands | 7 | 7 | 7 | 0 | 0.0% |

## Provenance

- Prompt version: `molhands-edit-model-v1.3`.
- Task-set SHA-256: `07c63b56b36136289e21a8d8b61e69f76455199f695915a70a3d203ccf4d7cc8`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
