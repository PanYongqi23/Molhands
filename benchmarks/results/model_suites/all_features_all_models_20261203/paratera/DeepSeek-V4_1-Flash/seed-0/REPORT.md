# MolHands paired model-edit experiment

Run: `MH-20261203T021917Z-model`

Model: `DeepSeek-V4.1-Flash`

Tasks: 70; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 19/70 | 27.1% | 7 | 35 | 9 | 0 | 70 | 131703 | ¥0.138014 |
| checked | 21/70 | 30.0% | 3 | 38 | 8 | 0 | 72 | 141350 | ¥0.147801 |
| rdkit_code | 42/70 | 60.0% | 14 | 4 | 9 | 1 | 81 | 166210 | ¥0.188414 |
| rdkit_mcp | 37/70 | 52.9% | 27 | 1 | 5 | 0 | 85 | 181065 | ¥0.184806 |
| molhands | 70/70 | 100.0% | 0 | 0 | 0 | 0 | 101 | 237081 | ¥0.242156 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | atom_edit | 4/7 | 57.1% | {"invalid": 2, "success": 4, "valid_but_wrong": 1} |
| freeform | bond_edit | 1/7 | 14.3% | {"invalid": 4, "success": 1, "valid_but_wrong": 2} |
| freeform | fused_ring | 0/12 | 0.0% | {"invalid": 12} |
| freeform | multistep | 0/15 | 0.0% | {"invalid": 15} |
| freeform | reject | 3/7 | 42.9% | {"rejection_mismatch": 4, "success": 3} |
| freeform | stereo_edit | 8/15 | 53.3% | {"rejection_mismatch": 5, "success": 8, "valid_but_wrong": 2} |
| freeform | substructure_replace | 3/7 | 42.9% | {"invalid": 2, "success": 3, "valid_but_wrong": 2} |
| checked | atom_edit | 4/7 | 57.1% | {"invalid": 2, "success": 4, "valid_but_wrong": 1} |
| checked | bond_edit | 1/7 | 14.3% | {"invalid": 5, "success": 1, "valid_but_wrong": 1} |
| checked | fused_ring | 0/12 | 0.0% | {"invalid": 12} |
| checked | multistep | 0/15 | 0.0% | {"invalid": 15} |
| checked | reject | 4/7 | 57.1% | {"rejection_mismatch": 3, "success": 4} |
| checked | stereo_edit | 9/15 | 60.0% | {"rejection_mismatch": 5, "success": 9, "valid_but_wrong": 1} |
| checked | substructure_replace | 3/7 | 42.9% | {"invalid": 4, "success": 3} |
| rdkit_code | atom_edit | 6/7 | 85.7% | {"success": 6, "valid_but_wrong": 1} |
| rdkit_code | bond_edit | 4/7 | 57.1% | {"invalid": 2, "success": 4, "valid_but_wrong": 1} |
| rdkit_code | fused_ring | 4/12 | 33.3% | {"invalid": 1, "success": 4, "valid_but_wrong": 7} |
| rdkit_code | multistep | 10/15 | 66.7% | {"invalid": 1, "success": 10, "valid_but_wrong": 4} |
| rdkit_code | reject | 3/7 | 42.9% | {"rejection_mismatch": 4, "success": 3} |
| rdkit_code | stereo_edit | 10/15 | 66.7% | {"rejection_mismatch": 4, "success": 10, "wrong_rejection": 1} |
| rdkit_code | substructure_replace | 5/7 | 71.4% | {"failed": 1, "success": 5, "valid_but_wrong": 1} |
| rdkit_mcp | atom_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | bond_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | fused_ring | 0/12 | 0.0% | {"invalid": 1, "valid_but_wrong": 11} |
| rdkit_mcp | multistep | 4/15 | 26.7% | {"success": 4, "valid_but_wrong": 11} |
| rdkit_mcp | reject | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | stereo_edit | 8/15 | 53.3% | {"success": 8, "valid_but_wrong": 2, "wrong_rejection": 5} |
| rdkit_mcp | substructure_replace | 4/7 | 57.1% | {"success": 4, "valid_but_wrong": 3} |
| molhands | atom_edit | 7/7 | 100.0% | {"success": 7} |
| molhands | bond_edit | 7/7 | 100.0% | {"success": 7} |
| molhands | fused_ring | 12/12 | 100.0% | {"success": 12} |
| molhands | multistep | 15/15 | 100.0% | {"success": 15} |
| molhands | reject | 7/7 | 100.0% | {"success": 7} |
| molhands | stereo_edit | 15/15 | 100.0% | {"success": 15} |
| molhands | substructure_replace | 7/7 | 100.0% | {"success": 7} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| checked | 2 | 1 | 0 | 0 | N/A |
| rdkit_code | 8 | 4 | 0 | 0 | N/A |
| rdkit_mcp | 12 | 7 | 0 | 0 | N/A |
| molhands | 12 | 12 | 12 | 0 | 0.0% |

## Provenance

- Prompt version: `molhands-edit-model-v1.5`.
- Task-set SHA-256: `3814afa1d7994f4d1b0a35c8f5463569b140790a7b902161cde3f76cd54915b6`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
