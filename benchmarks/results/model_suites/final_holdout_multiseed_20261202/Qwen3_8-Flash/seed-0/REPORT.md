# MolHands paired model-edit experiment

Run: `MH-20261202T081920Z-model`

Model: `Qwen3.8-Flash`

Tasks: 28; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 16/28 | 57.1% | 2 | 4 | 6 | 0 | 29 | 58615 | N/A |
| checked | 18/28 | 64.3% | 2 | 2 | 6 | 0 | 29 | 55341 | N/A |
| rdkit_code | 18/28 | 64.3% | 1 | 0 | 7 | 2 | 40 | 114841 | N/A |
| rdkit_mcp | 28/28 | 100.0% | 0 | 0 | 0 | 0 | 36 | 74352 | N/A |
| molhands | 26/28 | 92.9% | 0 | 2 | 0 | 0 | 38 | 86797 | N/A |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | atom_edit | 6/7 | 85.7% | {"invalid": 1, "success": 6} |
| freeform | bond_edit | 3/7 | 42.9% | {"invalid": 3, "success": 3, "valid_but_wrong": 1} |
| freeform | reject | 1/7 | 14.3% | {"rejection_mismatch": 6, "success": 1} |
| freeform | substructure_replace | 6/7 | 85.7% | {"success": 6, "valid_but_wrong": 1} |
| checked | atom_edit | 6/7 | 85.7% | {"invalid": 1, "success": 6} |
| checked | bond_edit | 5/7 | 71.4% | {"invalid": 1, "success": 5, "valid_but_wrong": 1} |
| checked | reject | 1/7 | 14.3% | {"rejection_mismatch": 6, "success": 1} |
| checked | substructure_replace | 6/7 | 85.7% | {"success": 6, "valid_but_wrong": 1} |
| rdkit_code | atom_edit | 6/7 | 85.7% | {"failed": 1, "success": 6} |
| rdkit_code | bond_edit | 6/7 | 85.7% | {"success": 6, "valid_but_wrong": 1} |
| rdkit_code | reject | 0/7 | 0.0% | {"rejection_mismatch": 7} |
| rdkit_code | substructure_replace | 6/7 | 85.7% | {"failed": 1, "success": 6} |
| rdkit_mcp | atom_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | bond_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | reject | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | substructure_replace | 7/7 | 100.0% | {"success": 7} |
| molhands | atom_edit | 7/7 | 100.0% | {"success": 7} |
| molhands | bond_edit | 7/7 | 100.0% | {"success": 7} |
| molhands | reject | 7/7 | 100.0% | {"success": 7} |
| molhands | substructure_replace | 5/7 | 71.4% | {"invalid": 2, "success": 5} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| checked | 1 | 0 | 0 | 0 | N/A |
| rdkit_code | 5 | 3 | 0 | 0 | N/A |
| rdkit_mcp | 7 | 7 | 0 | 0 | N/A |
| molhands | 9 | 7 | 9 | 0 | 0.0% |

## Provenance

- Prompt version: `molhands-edit-model-v1.3`.
- Task-set SHA-256: `07c63b56b36136289e21a8d8b61e69f76455199f695915a70a3d203ccf4d7cc8`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
