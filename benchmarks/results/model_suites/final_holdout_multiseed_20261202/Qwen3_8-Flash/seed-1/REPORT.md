# MolHands paired model-edit experiment

Run: `MH-20261202T082424Z-model`

Model: `Qwen3.8-Flash`

Tasks: 28; temperature: 0.0; seed: `1`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 15/28 | 53.6% | 3 | 4 | 6 | 0 | 28 | 54890 | N/A |
| checked | 16/28 | 57.1% | 3 | 3 | 6 | 0 | 30 | 57360 | N/A |
| rdkit_code | 18/28 | 64.3% | 3 | 1 | 6 | 0 | 34 | 85178 | N/A |
| rdkit_mcp | 28/28 | 100.0% | 0 | 0 | 0 | 0 | 36 | 74335 | N/A |
| molhands | 25/28 | 89.3% | 0 | 3 | 0 | 0 | 39 | 88457 | N/A |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | atom_edit | 6/7 | 85.7% | {"invalid": 1, "success": 6} |
| freeform | bond_edit | 2/7 | 28.6% | {"invalid": 3, "success": 2, "valid_but_wrong": 2} |
| freeform | reject | 1/7 | 14.3% | {"rejection_mismatch": 6, "success": 1} |
| freeform | substructure_replace | 6/7 | 85.7% | {"success": 6, "valid_but_wrong": 1} |
| checked | atom_edit | 6/7 | 85.7% | {"invalid": 1, "success": 6} |
| checked | bond_edit | 3/7 | 42.9% | {"invalid": 2, "success": 3, "valid_but_wrong": 2} |
| checked | reject | 1/7 | 14.3% | {"rejection_mismatch": 6, "success": 1} |
| checked | substructure_replace | 6/7 | 85.7% | {"success": 6, "valid_but_wrong": 1} |
| rdkit_code | atom_edit | 6/7 | 85.7% | {"success": 6, "valid_but_wrong": 1} |
| rdkit_code | bond_edit | 5/7 | 71.4% | {"invalid": 1, "success": 5, "valid_but_wrong": 1} |
| rdkit_code | reject | 1/7 | 14.3% | {"rejection_mismatch": 6, "success": 1} |
| rdkit_code | substructure_replace | 6/7 | 85.7% | {"success": 6, "valid_but_wrong": 1} |
| rdkit_mcp | atom_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | bond_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | reject | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | substructure_replace | 7/7 | 100.0% | {"success": 7} |
| molhands | atom_edit | 7/7 | 100.0% | {"success": 7} |
| molhands | bond_edit | 7/7 | 100.0% | {"success": 7} |
| molhands | reject | 7/7 | 100.0% | {"success": 7} |
| molhands | substructure_replace | 4/7 | 57.1% | {"invalid": 3, "success": 4} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| checked | 2 | 0 | 0 | 0 | N/A |
| rdkit_code | 2 | 1 | 0 | 0 | N/A |
| rdkit_mcp | 7 | 7 | 0 | 0 | N/A |
| molhands | 10 | 7 | 10 | 0 | 0.0% |

## Provenance

- Prompt version: `molhands-edit-model-v1.3`.
- Task-set SHA-256: `07c63b56b36136289e21a8d8b61e69f76455199f695915a70a3d203ccf4d7cc8`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
