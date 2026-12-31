# MolHands paired model-edit experiment

Run: `MH-20261215T063035Z-replay`

Model: `gpt-6.2-sol`

Tasks: 28; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| checked | 26/28 | 92.9% | 1 | 1 | 0 | 0 | 28 | 63220 | N/A |
| freeform | 26/28 | 92.9% | 1 | 1 | 0 | 0 | 28 | 63060 | N/A |
| molhands | 28/28 | 100.0% | 0 | 0 | 0 | 0 | 35 | 95804 | N/A |
| rdkit_code | 27/28 | 96.4% | 0 | 1 | 0 | 0 | 28 | 63871 | N/A |
| rdkit_mcp | 27/28 | 96.4% | 1 | 0 | 0 | 0 | 35 | 86550 | N/A |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| checked | atom_edit | 7/7 | 100.0% | {"success": 7} |
| checked | bond_edit | 6/7 | 85.7% | {"invalid": 1, "success": 6} |
| checked | reject | 7/7 | 100.0% | {"success": 7} |
| checked | substructure_replace | 6/7 | 85.7% | {"success": 6, "valid_but_wrong": 1} |
| freeform | atom_edit | 7/7 | 100.0% | {"success": 7} |
| freeform | bond_edit | 6/7 | 85.7% | {"invalid": 1, "success": 6} |
| freeform | reject | 7/7 | 100.0% | {"success": 7} |
| freeform | substructure_replace | 6/7 | 85.7% | {"success": 6, "valid_but_wrong": 1} |
| molhands | atom_edit | 7/7 | 100.0% | {"success": 7} |
| molhands | bond_edit | 7/7 | 100.0% | {"success": 7} |
| molhands | reject | 7/7 | 100.0% | {"success": 7} |
| molhands | substructure_replace | 7/7 | 100.0% | {"success": 7} |
| rdkit_code | atom_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_code | bond_edit | 6/7 | 85.7% | {"invalid": 1, "success": 6} |
| rdkit_code | reject | 7/7 | 100.0% | {"success": 7} |
| rdkit_code | substructure_replace | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | atom_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | bond_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | reject | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | substructure_replace | 6/7 | 85.7% | {"success": 6, "valid_but_wrong": 1} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| checked | 0 | 0 | 0 | 0 | N/A |
| freeform | 0 | 0 | 0 | 0 | N/A |
| molhands | 7 | 7 | 7 | 0 | 0.0% |
| rdkit_code | 0 | 0 | 0 | 0 | N/A |
| rdkit_mcp | 7 | 7 | 0 | 0 | N/A |

## Provenance

- Prompt version: `molhands-edit-model-v1.5`.
- Task-set SHA-256: `07c63b56b36136289e21a8d8b61e69f76455199f695915a70a3d203ccf4d7cc8`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
