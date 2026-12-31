# MolHands paired model-edit experiment

Run: `MH-20261215T062851Z-replay`

Model: `DeepSeek-V4.1-Flash`

Tasks: 70; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| checked | 29/70 | 41.4% | 5 | 36 | 0 | 0 | 73 | 146722 | ¥0.153612 |
| freeform | 27/70 | 38.6% | 9 | 34 | 0 | 0 | 70 | 131486 | ¥0.137566 |
| molhands | 68/70 | 97.1% | 2 | 0 | 0 | 0 | 101 | 236972 | ¥0.242001 |
| molhands_no_lineage | 70/70 | 100.0% | 0 | 0 | 0 | 0 | 101 | 232276 | ¥0.235645 |
| molhands_unguarded | 70/70 | 100.0% | 0 | 0 | 0 | 0 | 101 | 240872 | ¥0.245947 |
| rdkit_code | 49/70 | 70.0% | 17 | 3 | 1 | 0 | 76 | 153006 | ¥0.174453 |
| rdkit_mcp | 38/70 | 54.3% | 27 | 1 | 4 | 0 | 87 | 181789 | ¥0.185532 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| checked | atom_edit | 4/7 | 57.1% | {"invalid": 2, "success": 4, "valid_but_wrong": 1} |
| checked | bond_edit | 1/7 | 14.3% | {"invalid": 4, "success": 1, "valid_but_wrong": 2} |
| checked | fused_ring | 0/12 | 0.0% | {"invalid": 12} |
| checked | multistep | 0/15 | 0.0% | {"invalid": 15} |
| checked | reject | 7/7 | 100.0% | {"success": 7} |
| checked | stereo_edit | 14/15 | 93.3% | {"success": 14, "valid_but_wrong": 1} |
| checked | substructure_replace | 3/7 | 42.9% | {"invalid": 3, "success": 3, "valid_but_wrong": 1} |
| freeform | atom_edit | 4/7 | 57.1% | {"invalid": 2, "success": 4, "valid_but_wrong": 1} |
| freeform | bond_edit | 0/7 | 0.0% | {"invalid": 4, "valid_but_wrong": 3} |
| freeform | fused_ring | 0/12 | 0.0% | {"invalid": 12} |
| freeform | multistep | 0/15 | 0.0% | {"invalid": 15} |
| freeform | reject | 7/7 | 100.0% | {"success": 7} |
| freeform | stereo_edit | 12/15 | 80.0% | {"success": 12, "valid_but_wrong": 3} |
| freeform | substructure_replace | 4/7 | 57.1% | {"invalid": 1, "success": 4, "valid_but_wrong": 2} |
| molhands | atom_edit | 7/7 | 100.0% | {"success": 7} |
| molhands | bond_edit | 7/7 | 100.0% | {"success": 7} |
| molhands | fused_ring | 12/12 | 100.0% | {"success": 12} |
| molhands | multistep | 13/15 | 86.7% | {"success": 13, "valid_but_wrong": 2} |
| molhands | reject | 7/7 | 100.0% | {"success": 7} |
| molhands | stereo_edit | 15/15 | 100.0% | {"success": 15} |
| molhands | substructure_replace | 7/7 | 100.0% | {"success": 7} |
| molhands_no_lineage | atom_edit | 7/7 | 100.0% | {"success": 7} |
| molhands_no_lineage | bond_edit | 7/7 | 100.0% | {"success": 7} |
| molhands_no_lineage | fused_ring | 12/12 | 100.0% | {"success": 12} |
| molhands_no_lineage | multistep | 15/15 | 100.0% | {"success": 15} |
| molhands_no_lineage | reject | 7/7 | 100.0% | {"success": 7} |
| molhands_no_lineage | stereo_edit | 15/15 | 100.0% | {"success": 15} |
| molhands_no_lineage | substructure_replace | 7/7 | 100.0% | {"success": 7} |
| molhands_unguarded | atom_edit | 7/7 | 100.0% | {"success": 7} |
| molhands_unguarded | bond_edit | 7/7 | 100.0% | {"success": 7} |
| molhands_unguarded | fused_ring | 12/12 | 100.0% | {"success": 12} |
| molhands_unguarded | multistep | 15/15 | 100.0% | {"success": 15} |
| molhands_unguarded | reject | 7/7 | 100.0% | {"success": 7} |
| molhands_unguarded | stereo_edit | 15/15 | 100.0% | {"success": 15} |
| molhands_unguarded | substructure_replace | 7/7 | 100.0% | {"success": 7} |
| rdkit_code | atom_edit | 6/7 | 85.7% | {"success": 6, "valid_but_wrong": 1} |
| rdkit_code | bond_edit | 4/7 | 57.1% | {"invalid": 2, "success": 4, "valid_but_wrong": 1} |
| rdkit_code | fused_ring | 3/12 | 25.0% | {"invalid": 1, "success": 3, "valid_but_wrong": 8} |
| rdkit_code | multistep | 10/15 | 66.7% | {"success": 10, "valid_but_wrong": 5} |
| rdkit_code | reject | 7/7 | 100.0% | {"success": 7} |
| rdkit_code | stereo_edit | 13/15 | 86.7% | {"success": 13, "valid_but_wrong": 1, "wrong_rejection": 1} |
| rdkit_code | substructure_replace | 6/7 | 85.7% | {"success": 6, "valid_but_wrong": 1} |
| rdkit_mcp | atom_edit | 6/7 | 85.7% | {"success": 6, "valid_but_wrong": 1} |
| rdkit_mcp | bond_edit | 6/7 | 85.7% | {"success": 6, "valid_but_wrong": 1} |
| rdkit_mcp | fused_ring | 0/12 | 0.0% | {"invalid": 1, "valid_but_wrong": 11} |
| rdkit_mcp | multistep | 5/15 | 33.3% | {"success": 5, "valid_but_wrong": 10} |
| rdkit_mcp | reject | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | stereo_edit | 9/15 | 60.0% | {"success": 9, "valid_but_wrong": 2, "wrong_rejection": 4} |
| rdkit_mcp | substructure_replace | 5/7 | 71.4% | {"success": 5, "valid_but_wrong": 2} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| checked | 2 | 1 | 0 | 0 | N/A |
| freeform | 0 | 0 | 0 | 0 | N/A |
| molhands | 12 | 12 | 12 | 0 | 0.0% |
| molhands_no_lineage | 12 | 12 | 12 | 0 | 0.0% |
| molhands_unguarded | 12 | 12 | 12 | 0 | 0.0% |
| rdkit_code | 3 | 1 | 0 | 0 | N/A |
| rdkit_mcp | 13 | 8 | 0 | 0 | N/A |

## Provenance

- Prompt version: `molhands-edit-model-v1.5`.
- Task-set SHA-256: `3814afa1d7994f4d1b0a35c8f5463569b140790a7b902161cde3f76cd54915b6`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
