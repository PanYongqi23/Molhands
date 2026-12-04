# MolHands paired model-edit experiment

Run: `MH-20261203T074229Z-model`

Model: `Qwen3.8-Flash`

Tasks: 12; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 4/12 | 33.3% | 4 | 3 | 1 | 0 | 12 | 26177 | N/A |
| rdkit_mcp | 6/12 | 50.0% | 5 | 0 | 1 | 0 | 13 | 29818 | N/A |
| molhands | 12/12 | 100.0% | 0 | 0 | 0 | 0 | 14 | 36644 | N/A |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | atom_edit | 0/1 | 0.0% | {"invalid": 1} |
| freeform | fused_ring | 0/4 | 0.0% | {"invalid": 2, "valid_but_wrong": 2} |
| freeform | reject | 1/1 | 100.0% | {"success": 1} |
| freeform | stereo_edit | 1/4 | 25.0% | {"success": 1, "valid_but_wrong": 2, "wrong_rejection": 1} |
| freeform | substructure_replace | 2/2 | 100.0% | {"success": 2} |
| rdkit_mcp | atom_edit | 1/1 | 100.0% | {"success": 1} |
| rdkit_mcp | fused_ring | 0/4 | 0.0% | {"valid_but_wrong": 4} |
| rdkit_mcp | reject | 1/1 | 100.0% | {"success": 1} |
| rdkit_mcp | stereo_edit | 2/4 | 50.0% | {"success": 2, "valid_but_wrong": 1, "wrong_rejection": 1} |
| rdkit_mcp | substructure_replace | 2/2 | 100.0% | {"success": 2} |
| molhands | atom_edit | 1/1 | 100.0% | {"success": 1} |
| molhands | fused_ring | 4/4 | 100.0% | {"success": 4} |
| molhands | reject | 1/1 | 100.0% | {"success": 1} |
| molhands | stereo_edit | 4/4 | 100.0% | {"success": 4} |
| molhands | substructure_replace | 2/2 | 100.0% | {"success": 2} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| rdkit_mcp | 1 | 1 | 0 | 0 | N/A |
| molhands | 2 | 2 | 2 | 0 | 0.0% |

## Provenance

- Prompt version: `molhands-edit-model-v1.5`.
- Task-set SHA-256: `ed693cbe5fd6943f23f4bbc067b45a033c36a521cf8dec6de6c1ed0b8ae269b5`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
