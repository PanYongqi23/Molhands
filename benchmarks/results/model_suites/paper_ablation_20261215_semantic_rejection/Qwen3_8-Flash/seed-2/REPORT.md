# MolHands paired model-edit experiment

Run: `MH-20261215T062903Z-replay`

Model: `Qwen3.8-Flash`

Tasks: 70; temperature: 0.0; seed: `2`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| checked | 39/70 | 55.7% | 18 | 12 | 1 | 0 | 86 | 167704 | ¥0.180364 |
| freeform | 40/70 | 57.1% | 18 | 10 | 1 | 1 | 72 | 137340 | ¥0.148998 |
| molhands | 70/70 | 100.0% | 0 | 0 | 0 | 0 | 105 | 242561 | ¥0.249659 |
| molhands_no_lineage | 70/70 | 100.0% | 0 | 0 | 0 | 0 | 104 | 233767 | ¥0.238184 |
| molhands_unguarded | 70/70 | 100.0% | 0 | 0 | 0 | 0 | 103 | 239831 | ¥0.246768 |
| rdkit_code | 53/70 | 75.7% | 8 | 0 | 1 | 8 | 93 | 233270 | ¥0.297961 |
| rdkit_mcp | 39/70 | 55.7% | 23 | 5 | 2 | 1 | 107 | 217249 | ¥0.222660 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| checked | atom_edit | 6/7 | 85.7% | {"invalid": 1, "success": 6} |
| checked | bond_edit | 3/7 | 42.9% | {"invalid": 1, "success": 3, "valid_but_wrong": 3} |
| checked | fused_ring | 0/12 | 0.0% | {"invalid": 9, "valid_but_wrong": 3} |
| checked | multistep | 6/15 | 40.0% | {"invalid": 1, "success": 6, "valid_but_wrong": 8} |
| checked | reject | 7/7 | 100.0% | {"success": 7} |
| checked | stereo_edit | 11/15 | 73.3% | {"success": 11, "valid_but_wrong": 3, "wrong_rejection": 1} |
| checked | substructure_replace | 6/7 | 85.7% | {"success": 6, "valid_but_wrong": 1} |
| freeform | atom_edit | 6/7 | 85.7% | {"invalid": 1, "success": 6} |
| freeform | bond_edit | 4/7 | 57.1% | {"invalid": 1, "success": 4, "valid_but_wrong": 2} |
| freeform | fused_ring | 0/12 | 0.0% | {"failed": 1, "invalid": 6, "valid_but_wrong": 5} |
| freeform | multistep | 6/15 | 40.0% | {"invalid": 1, "success": 6, "valid_but_wrong": 8} |
| freeform | reject | 7/7 | 100.0% | {"success": 7} |
| freeform | stereo_edit | 11/15 | 73.3% | {"invalid": 1, "success": 11, "valid_but_wrong": 2, "wrong_rejection": 1} |
| freeform | substructure_replace | 6/7 | 85.7% | {"success": 6, "valid_but_wrong": 1} |
| molhands | atom_edit | 7/7 | 100.0% | {"success": 7} |
| molhands | bond_edit | 7/7 | 100.0% | {"success": 7} |
| molhands | fused_ring | 12/12 | 100.0% | {"success": 12} |
| molhands | multistep | 15/15 | 100.0% | {"success": 15} |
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
| rdkit_code | atom_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_code | bond_edit | 5/7 | 71.4% | {"failed": 1, "success": 5, "valid_but_wrong": 1} |
| rdkit_code | fused_ring | 2/12 | 16.7% | {"failed": 7, "success": 2, "valid_but_wrong": 3} |
| rdkit_code | multistep | 14/15 | 93.3% | {"success": 14, "valid_but_wrong": 1} |
| rdkit_code | reject | 7/7 | 100.0% | {"success": 7} |
| rdkit_code | stereo_edit | 13/15 | 86.7% | {"success": 13, "valid_but_wrong": 1, "wrong_rejection": 1} |
| rdkit_code | substructure_replace | 5/7 | 71.4% | {"success": 5, "valid_but_wrong": 2} |
| rdkit_mcp | atom_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | bond_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | fused_ring | 0/12 | 0.0% | {"failed": 1, "invalid": 5, "valid_but_wrong": 6} |
| rdkit_mcp | multistep | 0/15 | 0.0% | {"valid_but_wrong": 15} |
| rdkit_mcp | reject | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | stereo_edit | 11/15 | 73.3% | {"success": 11, "valid_but_wrong": 2, "wrong_rejection": 2} |
| rdkit_mcp | substructure_replace | 7/7 | 100.0% | {"success": 7} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| checked | 10 | 0 | 0 | 0 | N/A |
| freeform | 0 | 0 | 0 | 0 | N/A |
| molhands | 12 | 12 | 12 | 0 | 0.0% |
| molhands_no_lineage | 12 | 12 | 12 | 0 | 0.0% |
| molhands_unguarded | 12 | 12 | 12 | 0 | 0.0% |
| rdkit_code | 7 | 5 | 0 | 0 | N/A |
| rdkit_mcp | 24 | 10 | 0 | 0 | N/A |

## Provenance

- Prompt version: `molhands-edit-model-v1.5`.
- Task-set SHA-256: `3814afa1d7994f4d1b0a35c8f5463569b140790a7b902161cde3f76cd54915b6`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
