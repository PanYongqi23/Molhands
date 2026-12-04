# MolHands paired model-edit experiment

Run: `MH-20261202T082729Z-model`

Model: `GLM-4-FlashX`

Tasks: 28; temperature: 0.0; seed: `1`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 1/28 | 3.6% | 18 | 2 | 7 | 0 | 28 | 53684 | N/A |
| checked | 1/28 | 3.6% | 10 | 10 | 7 | 0 | 38 | 71156 | N/A |
| rdkit_code | 2/28 | 7.1% | 0 | 15 | 5 | 6 | 57 | 127307 | N/A |
| rdkit_mcp | 23/28 | 82.1% | 3 | 2 | 0 | 0 | 42 | 85973 | N/A |
| molhands | 26/28 | 92.9% | 2 | 0 | 0 | 0 | 35 | 77008 | N/A |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | atom_edit | 0/7 | 0.0% | {"valid_but_wrong": 7} |
| freeform | bond_edit | 0/7 | 0.0% | {"invalid": 1, "valid_but_wrong": 6} |
| freeform | reject | 0/7 | 0.0% | {"rejection_mismatch": 7} |
| freeform | substructure_replace | 1/7 | 14.3% | {"invalid": 1, "success": 1, "valid_but_wrong": 5} |
| checked | atom_edit | 0/7 | 0.0% | {"invalid": 1, "valid_but_wrong": 6} |
| checked | bond_edit | 0/7 | 0.0% | {"invalid": 7} |
| checked | reject | 0/7 | 0.0% | {"rejection_mismatch": 7} |
| checked | substructure_replace | 1/7 | 14.3% | {"invalid": 2, "success": 1, "valid_but_wrong": 4} |
| rdkit_code | atom_edit | 0/7 | 0.0% | {"failed": 1, "invalid": 6} |
| rdkit_code | bond_edit | 2/7 | 28.6% | {"failed": 1, "invalid": 4, "success": 2} |
| rdkit_code | reject | 0/7 | 0.0% | {"failed": 2, "rejection_mismatch": 5} |
| rdkit_code | substructure_replace | 0/7 | 0.0% | {"failed": 2, "invalid": 5} |
| rdkit_mcp | atom_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | bond_edit | 5/7 | 71.4% | {"invalid": 2, "success": 5} |
| rdkit_mcp | reject | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | substructure_replace | 4/7 | 57.1% | {"success": 4, "valid_but_wrong": 3} |
| molhands | atom_edit | 7/7 | 100.0% | {"success": 7} |
| molhands | bond_edit | 7/7 | 100.0% | {"success": 7} |
| molhands | reject | 7/7 | 100.0% | {"success": 7} |
| molhands | substructure_replace | 5/7 | 71.4% | {"success": 5, "valid_but_wrong": 2} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| checked | 10 | 0 | 0 | 0 | N/A |
| rdkit_code | 23 | 1 | 0 | 0 | N/A |
| rdkit_mcp | 9 | 7 | 0 | 0 | N/A |
| molhands | 7 | 7 | 7 | 0 | 0.0% |

## Provenance

- Prompt version: `molhands-edit-model-v1.3`.
- Task-set SHA-256: `07c63b56b36136289e21a8d8b61e69f76455199f695915a70a3d203ccf4d7cc8`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
