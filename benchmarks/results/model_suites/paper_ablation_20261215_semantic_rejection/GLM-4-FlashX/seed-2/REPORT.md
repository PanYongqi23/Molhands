# MolHands paired model-edit experiment

Run: `MH-20261215T062858Z-replay`

Model: `GLM-4-FlashX`

Tasks: 70; temperature: 0.0; seed: `2`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| checked | 19/70 | 27.1% | 19 | 32 | 0 | 0 | 99 | 184491 | ¥0.190125 |
| freeform | 18/70 | 25.7% | 37 | 14 | 1 | 0 | 70 | 125326 | ¥0.129803 |
| molhands | 60/70 | 85.7% | 0 | 0 | 0 | 10 | 119 | 255728 | ¥0.262261 |
| molhands_no_lineage | 60/70 | 85.7% | 1 | 1 | 0 | 8 | 117 | 245711 | ¥0.249772 |
| molhands_unguarded | 59/70 | 84.3% | 0 | 0 | 0 | 11 | 120 | 261099 | ¥0.267656 |
| rdkit_code | 10/70 | 14.3% | 1 | 45 | 2 | 12 | 151 | 295284 | ¥0.321820 |
| rdkit_mcp | 25/70 | 35.7% | 33 | 6 | 4 | 2 | 97 | 203427 | N/A |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| checked | atom_edit | 1/7 | 14.3% | {"invalid": 1, "success": 1, "valid_but_wrong": 5} |
| checked | bond_edit | 0/7 | 0.0% | {"invalid": 7} |
| checked | fused_ring | 0/12 | 0.0% | {"invalid": 9, "valid_but_wrong": 3} |
| checked | multistep | 4/15 | 26.7% | {"invalid": 4, "success": 4, "valid_but_wrong": 7} |
| checked | reject | 7/7 | 100.0% | {"success": 7} |
| checked | stereo_edit | 7/15 | 46.7% | {"invalid": 7, "success": 7, "valid_but_wrong": 1} |
| checked | substructure_replace | 0/7 | 0.0% | {"invalid": 4, "valid_but_wrong": 3} |
| freeform | atom_edit | 1/7 | 14.3% | {"success": 1, "valid_but_wrong": 6} |
| freeform | bond_edit | 0/7 | 0.0% | {"invalid": 2, "valid_but_wrong": 5} |
| freeform | fused_ring | 0/12 | 0.0% | {"invalid": 5, "valid_but_wrong": 7} |
| freeform | multistep | 4/15 | 26.7% | {"invalid": 5, "success": 4, "valid_but_wrong": 6} |
| freeform | reject | 7/7 | 100.0% | {"success": 7} |
| freeform | stereo_edit | 6/15 | 40.0% | {"invalid": 1, "success": 6, "valid_but_wrong": 7, "wrong_rejection": 1} |
| freeform | substructure_replace | 0/7 | 0.0% | {"invalid": 1, "valid_but_wrong": 6} |
| molhands | atom_edit | 7/7 | 100.0% | {"success": 7} |
| molhands | bond_edit | 7/7 | 100.0% | {"success": 7} |
| molhands | fused_ring | 12/12 | 100.0% | {"success": 12} |
| molhands | multistep | 5/15 | 33.3% | {"failed": 10, "success": 5} |
| molhands | reject | 7/7 | 100.0% | {"success": 7} |
| molhands | stereo_edit | 15/15 | 100.0% | {"success": 15} |
| molhands | substructure_replace | 7/7 | 100.0% | {"success": 7} |
| molhands_no_lineage | atom_edit | 7/7 | 100.0% | {"success": 7} |
| molhands_no_lineage | bond_edit | 7/7 | 100.0% | {"success": 7} |
| molhands_no_lineage | fused_ring | 12/12 | 100.0% | {"success": 12} |
| molhands_no_lineage | multistep | 6/15 | 40.0% | {"failed": 8, "success": 6, "valid_but_wrong": 1} |
| molhands_no_lineage | reject | 7/7 | 100.0% | {"success": 7} |
| molhands_no_lineage | stereo_edit | 14/15 | 93.3% | {"invalid": 1, "success": 14} |
| molhands_no_lineage | substructure_replace | 7/7 | 100.0% | {"success": 7} |
| molhands_unguarded | atom_edit | 7/7 | 100.0% | {"success": 7} |
| molhands_unguarded | bond_edit | 7/7 | 100.0% | {"success": 7} |
| molhands_unguarded | fused_ring | 12/12 | 100.0% | {"success": 12} |
| molhands_unguarded | multistep | 4/15 | 26.7% | {"failed": 11, "success": 4} |
| molhands_unguarded | reject | 7/7 | 100.0% | {"success": 7} |
| molhands_unguarded | stereo_edit | 15/15 | 100.0% | {"success": 15} |
| molhands_unguarded | substructure_replace | 7/7 | 100.0% | {"success": 7} |
| rdkit_code | atom_edit | 0/7 | 0.0% | {"invalid": 7} |
| rdkit_code | bond_edit | 3/7 | 42.9% | {"failed": 1, "invalid": 2, "success": 3, "valid_but_wrong": 1} |
| rdkit_code | fused_ring | 0/12 | 0.0% | {"failed": 1, "invalid": 11} |
| rdkit_code | multistep | 0/15 | 0.0% | {"failed": 2, "invalid": 13} |
| rdkit_code | reject | 4/7 | 57.1% | {"failed": 3, "success": 4} |
| rdkit_code | stereo_edit | 3/15 | 20.0% | {"failed": 2, "invalid": 8, "success": 3, "wrong_rejection": 2} |
| rdkit_code | substructure_replace | 0/7 | 0.0% | {"failed": 3, "invalid": 4} |
| rdkit_mcp | atom_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | bond_edit | 6/7 | 85.7% | {"invalid": 1, "success": 6} |
| rdkit_mcp | fused_ring | 0/12 | 0.0% | {"valid_but_wrong": 12} |
| rdkit_mcp | multistep | 1/15 | 6.7% | {"success": 1, "valid_but_wrong": 14} |
| rdkit_mcp | reject | 6/7 | 85.7% | {"failed": 1, "success": 6} |
| rdkit_mcp | stereo_edit | 2/15 | 13.3% | {"failed": 1, "invalid": 4, "success": 2, "valid_but_wrong": 4, "wrong_rejection": 4} |
| rdkit_mcp | substructure_replace | 3/7 | 42.9% | {"invalid": 1, "success": 3, "valid_but_wrong": 3} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| checked | 29 | 1 | 0 | 0 | N/A |
| freeform | 0 | 0 | 0 | 0 | N/A |
| molhands | 22 | 12 | 22 | 0 | 0.0% |
| molhands_no_lineage | 21 | 12 | 21 | 0 | 0.0% |
| molhands_unguarded | 23 | 12 | 23 | 0 | 0.0% |
| rdkit_code | 61 | 7 | 0 | 0 | N/A |
| rdkit_mcp | 15 | 7 | 0 | 0 | N/A |

## Provenance

- Prompt version: `molhands-edit-model-v1.5`.
- Task-set SHA-256: `3814afa1d7994f4d1b0a35c8f5463569b140790a7b902161cde3f76cd54915b6`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
