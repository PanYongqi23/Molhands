# MolHands paired model-edit experiment

Run: `MH-20261203T025344Z-model`

Model: `gpt-5.6-luna`

Tasks: 70; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 47/70 | 67.1% | 3 | 13 | 7 | 0 | 70 | 165490 | N/A |
| checked | 50/70 | 71.4% | 7 | 7 | 6 | 0 | 76 | 184143 | N/A |
| rdkit_code | 45/70 | 64.3% | 10 | 2 | 11 | 2 | 73 | 176701 | N/A |
| rdkit_mcp | 48/70 | 68.6% | 16 | 0 | 5 | 1 | 83 | 224630 | N/A |
| molhands | 67/70 | 95.7% | 3 | 0 | 0 | 0 | 102 | 248459 | N/A |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | atom_edit | 7/7 | 100.0% | {"success": 7} |
| freeform | bond_edit | 4/7 | 57.1% | {"invalid": 3, "success": 4} |
| freeform | fused_ring | 3/12 | 25.0% | {"invalid": 9, "success": 3} |
| freeform | multistep | 11/15 | 73.3% | {"invalid": 1, "success": 11, "valid_but_wrong": 3} |
| freeform | reject | 5/7 | 71.4% | {"rejection_mismatch": 2, "success": 5} |
| freeform | stereo_edit | 10/15 | 66.7% | {"rejection_mismatch": 4, "success": 10, "wrong_rejection": 1} |
| freeform | substructure_replace | 7/7 | 100.0% | {"success": 7} |
| checked | atom_edit | 7/7 | 100.0% | {"success": 7} |
| checked | bond_edit | 5/7 | 71.4% | {"invalid": 2, "success": 5} |
| checked | fused_ring | 4/12 | 33.3% | {"invalid": 5, "success": 4, "valid_but_wrong": 3} |
| checked | multistep | 11/15 | 73.3% | {"success": 11, "valid_but_wrong": 4} |
| checked | reject | 6/7 | 85.7% | {"rejection_mismatch": 1, "success": 6} |
| checked | stereo_edit | 10/15 | 66.7% | {"rejection_mismatch": 5, "success": 10} |
| checked | substructure_replace | 7/7 | 100.0% | {"success": 7} |
| rdkit_code | atom_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_code | bond_edit | 5/7 | 71.4% | {"invalid": 2, "success": 5} |
| rdkit_code | fused_ring | 4/12 | 33.3% | {"failed": 2, "success": 4, "valid_but_wrong": 6} |
| rdkit_code | multistep | 11/15 | 73.3% | {"success": 11, "valid_but_wrong": 4} |
| rdkit_code | reject | 1/7 | 14.3% | {"rejection_mismatch": 6, "success": 1} |
| rdkit_code | stereo_edit | 10/15 | 66.7% | {"rejection_mismatch": 3, "success": 10, "wrong_rejection": 2} |
| rdkit_code | substructure_replace | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | atom_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | bond_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | fused_ring | 6/12 | 50.0% | {"failed": 1, "success": 6, "valid_but_wrong": 5} |
| rdkit_mcp | multistep | 4/15 | 26.7% | {"success": 4, "valid_but_wrong": 11} |
| rdkit_mcp | reject | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | stereo_edit | 10/15 | 66.7% | {"success": 10, "wrong_rejection": 5} |
| rdkit_mcp | substructure_replace | 7/7 | 100.0% | {"success": 7} |
| molhands | atom_edit | 7/7 | 100.0% | {"success": 7} |
| molhands | bond_edit | 7/7 | 100.0% | {"success": 7} |
| molhands | fused_ring | 12/12 | 100.0% | {"success": 12} |
| molhands | multistep | 12/15 | 80.0% | {"success": 12, "valid_but_wrong": 3} |
| molhands | reject | 7/7 | 100.0% | {"success": 7} |
| molhands | stereo_edit | 15/15 | 100.0% | {"success": 15} |
| molhands | substructure_replace | 7/7 | 100.0% | {"success": 7} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| checked | 4 | 1 | 0 | 0 | N/A |
| rdkit_code | 3 | 3 | 0 | 0 | N/A |
| rdkit_mcp | 11 | 11 | 0 | 0 | N/A |
| molhands | 13 | 13 | 13 | 1 | 7.7% |

## Provenance

- Prompt version: `molhands-edit-model-v1.5`.
- Task-set SHA-256: `3814afa1d7994f4d1b0a35c8f5463569b140790a7b902161cde3f76cd54915b6`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
