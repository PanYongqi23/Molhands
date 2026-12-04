# MolHands paired model-edit experiment

Run: `MH-20261203T022421Z-model`

Model: `GLM-4-FlashX`

Tasks: 70; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 7/70 | 10.0% | 36 | 15 | 12 | 0 | 70 | 125343 | ¥0.012534 |
| checked | 7/70 | 10.0% | 17 | 33 | 12 | 1 | 101 | 194983 | ¥0.019498 |
| rdkit_code | 3/70 | 4.3% | 0 | 50 | 8 | 9 | 156 | 301105 | ¥0.030111 |
| rdkit_mcp | 24/70 | 34.3% | 33 | 7 | 5 | 1 | 97 | 204659 | ¥0.020466 |
| molhands | 60/70 | 85.7% | 1 | 0 | 0 | 9 | 119 | 256020 | ¥0.025602 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | atom_edit | 1/7 | 14.3% | {"success": 1, "valid_but_wrong": 6} |
| freeform | bond_edit | 0/7 | 0.0% | {"invalid": 2, "valid_but_wrong": 5} |
| freeform | fused_ring | 0/12 | 0.0% | {"invalid": 6, "valid_but_wrong": 6} |
| freeform | multistep | 4/15 | 26.7% | {"invalid": 4, "success": 4, "valid_but_wrong": 7} |
| freeform | reject | 0/7 | 0.0% | {"rejection_mismatch": 7} |
| freeform | stereo_edit | 2/15 | 13.3% | {"invalid": 1, "rejection_mismatch": 4, "success": 2, "valid_but_wrong": 7, "wrong_rejection": 1} |
| freeform | substructure_replace | 0/7 | 0.0% | {"invalid": 2, "valid_but_wrong": 5} |
| checked | atom_edit | 1/7 | 14.3% | {"invalid": 1, "success": 1, "valid_but_wrong": 5} |
| checked | bond_edit | 0/7 | 0.0% | {"invalid": 7} |
| checked | fused_ring | 0/12 | 0.0% | {"failed": 1, "invalid": 9, "valid_but_wrong": 2} |
| checked | multistep | 4/15 | 26.7% | {"invalid": 4, "success": 4, "valid_but_wrong": 7} |
| checked | reject | 0/7 | 0.0% | {"rejection_mismatch": 7} |
| checked | stereo_edit | 2/15 | 13.3% | {"invalid": 7, "rejection_mismatch": 5, "success": 2, "valid_but_wrong": 1} |
| checked | substructure_replace | 0/7 | 0.0% | {"invalid": 5, "valid_but_wrong": 2} |
| rdkit_code | atom_edit | 0/7 | 0.0% | {"invalid": 7} |
| rdkit_code | bond_edit | 2/7 | 28.6% | {"failed": 1, "invalid": 4, "success": 2} |
| rdkit_code | fused_ring | 0/12 | 0.0% | {"invalid": 12} |
| rdkit_code | multistep | 0/15 | 0.0% | {"failed": 2, "invalid": 13} |
| rdkit_code | reject | 1/7 | 14.3% | {"failed": 3, "rejection_mismatch": 3, "success": 1} |
| rdkit_code | stereo_edit | 0/15 | 0.0% | {"failed": 2, "invalid": 8, "rejection_mismatch": 4, "wrong_rejection": 1} |
| rdkit_code | substructure_replace | 0/7 | 0.0% | {"failed": 1, "invalid": 6} |
| rdkit_mcp | atom_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | bond_edit | 6/7 | 85.7% | {"invalid": 1, "success": 6} |
| rdkit_mcp | fused_ring | 0/12 | 0.0% | {"valid_but_wrong": 12} |
| rdkit_mcp | multistep | 1/15 | 6.7% | {"success": 1, "valid_but_wrong": 14} |
| rdkit_mcp | reject | 6/7 | 85.7% | {"failed": 1, "success": 6} |
| rdkit_mcp | stereo_edit | 1/15 | 6.7% | {"invalid": 5, "rejection_mismatch": 1, "success": 1, "valid_but_wrong": 4, "wrong_rejection": 4} |
| rdkit_mcp | substructure_replace | 3/7 | 42.9% | {"invalid": 1, "success": 3, "valid_but_wrong": 3} |
| molhands | atom_edit | 7/7 | 100.0% | {"success": 7} |
| molhands | bond_edit | 7/7 | 100.0% | {"success": 7} |
| molhands | fused_ring | 12/12 | 100.0% | {"success": 12} |
| molhands | multistep | 5/15 | 33.3% | {"failed": 9, "success": 5, "valid_but_wrong": 1} |
| molhands | reject | 7/7 | 100.0% | {"success": 7} |
| molhands | stereo_edit | 15/15 | 100.0% | {"success": 15} |
| molhands | substructure_replace | 7/7 | 100.0% | {"success": 7} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| checked | 30 | 0 | 0 | 0 | N/A |
| rdkit_code | 65 | 1 | 0 | 0 | N/A |
| rdkit_mcp | 15 | 6 | 0 | 0 | N/A |
| molhands | 21 | 12 | 21 | 0 | 0.0% |

## Provenance

- Prompt version: `molhands-edit-model-v1.5`.
- Task-set SHA-256: `3814afa1d7994f4d1b0a35c8f5463569b140790a7b902161cde3f76cd54915b6`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
