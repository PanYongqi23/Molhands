# MolHands paired model-edit experiment

Run: `MH-20261202T081059Z-model`

Model: `gpt-5.6-luna`

Tasks: 28; temperature: 0.0; seed: `1`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 18/28 | 64.3% | 0 | 3 | 7 | 0 | 28 | 62982 | N/A |
| checked | 18/28 | 64.3% | 1 | 2 | 7 | 0 | 28 | 62689 | N/A |
| rdkit_code | 20/28 | 71.4% | 0 | 1 | 7 | 0 | 28 | 66055 | N/A |
| rdkit_mcp | 21/28 | 75.0% | 0 | 0 | 7 | 0 | 35 | 77466 | N/A |
| molhands | 28/28 | 100.0% | 0 | 0 | 0 | 0 | 35 | 85146 | N/A |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | atom_edit | 7/7 | 100.0% | {"success": 7} |
| freeform | bond_edit | 4/7 | 57.1% | {"invalid": 3, "success": 4} |
| freeform | reject | 0/7 | 0.0% | {"rejection_mismatch": 7} |
| freeform | substructure_replace | 7/7 | 100.0% | {"success": 7} |
| checked | atom_edit | 7/7 | 100.0% | {"success": 7} |
| checked | bond_edit | 5/7 | 71.4% | {"invalid": 2, "success": 5} |
| checked | reject | 0/7 | 0.0% | {"rejection_mismatch": 7} |
| checked | substructure_replace | 6/7 | 85.7% | {"success": 6, "valid_but_wrong": 1} |
| rdkit_code | atom_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_code | bond_edit | 6/7 | 85.7% | {"invalid": 1, "success": 6} |
| rdkit_code | reject | 0/7 | 0.0% | {"rejection_mismatch": 7} |
| rdkit_code | substructure_replace | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | atom_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | bond_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | reject | 0/7 | 0.0% | {"rejection_mismatch": 7} |
| rdkit_mcp | substructure_replace | 7/7 | 100.0% | {"success": 7} |
| molhands | atom_edit | 7/7 | 100.0% | {"success": 7} |
| molhands | bond_edit | 7/7 | 100.0% | {"success": 7} |
| molhands | reject | 7/7 | 100.0% | {"success": 7} |
| molhands | substructure_replace | 7/7 | 100.0% | {"success": 7} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| checked | 0 | 0 | 0 | 0 | N/A |
| rdkit_code | 0 | 0 | 0 | 0 | N/A |
| rdkit_mcp | 7 | 0 | 0 | 0 | N/A |
| molhands | 7 | 7 | 7 | 0 | 0.0% |

## Provenance

- Prompt version: `molhands-edit-model-v1.3`.
- Task-set SHA-256: `80e44e664166c62a1d1a1bec930da8cb31459fc76ccd652da4c50b6cff36230b`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
