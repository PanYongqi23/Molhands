# MolHands paired model-edit experiment

Run: `MH-20261203T022157Z-model`

Model: `Qwen3.8-Flash`

Tasks: 70; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 30/70 | 42.9% | 18 | 10 | 11 | 1 | 72 | 135198 | ¥0.145995 |
| checked | 30/70 | 42.9% | 15 | 14 | 11 | 0 | 83 | 151790 | ¥0.161383 |
| rdkit_code | 39/70 | 55.7% | 6 | 1 | 11 | 13 | 97 | 248039 | ¥0.316921 |
| rdkit_mcp | 37/70 | 52.9% | 25 | 4 | 4 | 0 | 104 | 210250 | ¥0.215510 |
| molhands | 70/70 | 100.0% | 0 | 0 | 0 | 0 | 103 | 235496 | ¥0.242594 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | atom_edit | 6/7 | 85.7% | {"invalid": 1, "success": 6} |
| freeform | bond_edit | 3/7 | 42.9% | {"invalid": 2, "success": 3, "valid_but_wrong": 2} |
| freeform | fused_ring | 0/12 | 0.0% | {"invalid": 6, "valid_but_wrong": 6} |
| freeform | multistep | 7/15 | 46.7% | {"success": 7, "valid_but_wrong": 8} |
| freeform | reject | 1/7 | 14.3% | {"rejection_mismatch": 6, "success": 1} |
| freeform | stereo_edit | 7/15 | 46.7% | {"invalid": 1, "rejection_mismatch": 4, "success": 7, "valid_but_wrong": 2, "wrong_rejection": 1} |
| freeform | substructure_replace | 6/7 | 85.7% | {"failed": 1, "success": 6} |
| checked | atom_edit | 6/7 | 85.7% | {"invalid": 1, "success": 6} |
| checked | bond_edit | 2/7 | 28.6% | {"invalid": 2, "success": 2, "valid_but_wrong": 3} |
| checked | fused_ring | 0/12 | 0.0% | {"invalid": 9, "valid_but_wrong": 3} |
| checked | multistep | 7/15 | 46.7% | {"invalid": 2, "success": 7, "valid_but_wrong": 6} |
| checked | reject | 1/7 | 14.3% | {"rejection_mismatch": 6, "success": 1} |
| checked | stereo_edit | 7/15 | 46.7% | {"rejection_mismatch": 4, "success": 7, "valid_but_wrong": 3, "wrong_rejection": 1} |
| checked | substructure_replace | 7/7 | 100.0% | {"success": 7} |
| rdkit_code | atom_edit | 6/7 | 85.7% | {"failed": 1, "success": 6} |
| rdkit_code | bond_edit | 5/7 | 71.4% | {"failed": 2, "success": 5} |
| rdkit_code | fused_ring | 0/12 | 0.0% | {"failed": 10, "invalid": 1, "valid_but_wrong": 1} |
| rdkit_code | multistep | 13/15 | 86.7% | {"success": 13, "valid_but_wrong": 2} |
| rdkit_code | reject | 1/7 | 14.3% | {"rejection_mismatch": 6, "success": 1} |
| rdkit_code | stereo_edit | 7/15 | 46.7% | {"rejection_mismatch": 3, "success": 7, "valid_but_wrong": 3, "wrong_rejection": 2} |
| rdkit_code | substructure_replace | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | atom_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | bond_edit | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | fused_ring | 0/12 | 0.0% | {"invalid": 4, "valid_but_wrong": 8} |
| rdkit_mcp | multistep | 0/15 | 0.0% | {"valid_but_wrong": 15} |
| rdkit_mcp | reject | 7/7 | 100.0% | {"success": 7} |
| rdkit_mcp | stereo_edit | 9/15 | 60.0% | {"rejection_mismatch": 2, "success": 9, "valid_but_wrong": 2, "wrong_rejection": 2} |
| rdkit_mcp | substructure_replace | 7/7 | 100.0% | {"success": 7} |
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
| checked | 9 | 0 | 0 | 0 | N/A |
| rdkit_code | 13 | 6 | 0 | 0 | N/A |
| rdkit_mcp | 23 | 8 | 0 | 0 | N/A |
| molhands | 12 | 12 | 12 | 0 | 0.0% |

## Provenance

- Prompt version: `molhands-edit-model-v1.5`.
- Task-set SHA-256: `3814afa1d7994f4d1b0a35c8f5463569b140790a7b902161cde3f76cd54915b6`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
