# MolHands paired model-edit experiment

Run: `MH-20261203T074201Z-model`

Model: `GLM-4-FlashX`

Tasks: 12; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 1/12 | 8.3% | 8 | 1 | 2 | 0 | 12 | 25380 | N/A |
| rdkit_mcp | 3/12 | 25.0% | 5 | 3 | 1 | 0 | 20 | 54248 | N/A |
| molhands | 12/12 | 100.0% | 0 | 0 | 0 | 0 | 14 | 36675 | N/A |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | atom_edit | 0/1 | 0.0% | {"valid_but_wrong": 1} |
| freeform | fused_ring | 0/4 | 0.0% | {"invalid": 1, "valid_but_wrong": 3} |
| freeform | reject | 0/1 | 0.0% | {"rejection_mismatch": 1} |
| freeform | stereo_edit | 0/4 | 0.0% | {"valid_but_wrong": 3, "wrong_rejection": 1} |
| freeform | substructure_replace | 1/2 | 50.0% | {"success": 1, "valid_but_wrong": 1} |
| rdkit_mcp | atom_edit | 1/1 | 100.0% | {"success": 1} |
| rdkit_mcp | fused_ring | 0/4 | 0.0% | {"valid_but_wrong": 4} |
| rdkit_mcp | reject | 1/1 | 100.0% | {"success": 1} |
| rdkit_mcp | stereo_edit | 0/4 | 0.0% | {"invalid": 2, "valid_but_wrong": 1, "wrong_rejection": 1} |
| rdkit_mcp | substructure_replace | 1/2 | 50.0% | {"invalid": 1, "success": 1} |
| molhands | atom_edit | 1/1 | 100.0% | {"success": 1} |
| molhands | fused_ring | 4/4 | 100.0% | {"success": 4} |
| molhands | reject | 1/1 | 100.0% | {"success": 1} |
| molhands | stereo_edit | 4/4 | 100.0% | {"success": 4} |
| molhands | substructure_replace | 2/2 | 100.0% | {"success": 2} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| rdkit_mcp | 4 | 1 | 0 | 0 | N/A |
| molhands | 2 | 2 | 2 | 0 | 0.0% |

## Provenance

- Prompt version: `molhands-edit-model-v1.5`.
- Task-set SHA-256: `ed693cbe5fd6943f23f4bbc067b45a033c36a521cf8dec6de6c1ed0b8ae269b5`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
