# MolHands paired model-edit experiment

Run: `MH-20261203T020550Z-replay`

Model: `gpt-5.6-luna`

Tasks: 28; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| checked | 25/28 | 89.3% | 0 | 2 | 1 | 0 | 29 | 71481 | N/A |
| freeform | 24/28 | 85.7% | 0 | 2 | 2 | 0 | 28 | 67157 | N/A |
| molhands | 28/28 | 100.0% | 0 | 0 | 0 | 0 | 35 | 99304 | N/A |
| rdkit_code | 22/28 | 78.6% | 0 | 1 | 5 | 0 | 29 | 76281 | N/A |
| rdkit_mcp | 28/28 | 100.0% | 0 | 0 | 0 | 0 | 35 | 87823 | N/A |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| checked | atom_edit | 7/7 | 100.0% | {"success": 7} |
| checked | bond_edit | 5/7 | 71.4% | {"invalid": 2, "success": 5} |
| checked | reject | 6/7 | 85.7% | {"rejection_mismatch": 1, "success": 6} |
| checked | substructure_replace | 7/7 | 100.0% | {"success": 7} |
| freeform | atom_edit | 7/7 | 100.0% | {"success": 7} |
| freeform | bond_edit | 5/7 | 71.4% | {"invalid": 2, "success": 5} |
| freeform | reject | 5/7 | 71.4% | {"rejection_mismatch": 2, "success": 5} |
| freeform | substructure_replace | 7/7 | 100.0% | {"success": 7} |
| molhands | atom_edit | 7/7 | 100.0% | {"success": 7} |
| molhands | bond_edit | 7/7 | 100.0% | {"success": 7} |
| molhands | reject | 7/7 | 100.0% | {"success": 7} |
| molhands | substructure_replace | 7/7 | 100.0% | {"success": 7} |
| rdkit_code | atom_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_code | bond_edit | 6/7 | 85.7% | {"invalid": 1, "success": 6} |
| rdkit_code | reject | 2/7 | 28.6% | {"rejection_mismatch": 5, "success": 2} |
| rdkit_code | substructure_replace | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | atom_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | bond_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | reject | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | substructure_replace | 7/7 | 100.0% | {"success": 7} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| checked | 1 | 1 | 0 | 0 | N/A |
| freeform | 0 | 0 | 0 | 0 | N/A |
| molhands | 7 | 7 | 7 | 0 | 0.0% |
| rdkit_code | 1 | 1 | 0 | 0 | N/A |
| rdkit_mcp | 7 | 7 | 0 | 0 | N/A |

## Provenance

- Prompt version: `molhands-edit-model-v1.5`.
- Task-set SHA-256: `07c63b56b36136289e21a8d8b61e69f76455199f695915a70a3d203ccf4d7cc8`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
