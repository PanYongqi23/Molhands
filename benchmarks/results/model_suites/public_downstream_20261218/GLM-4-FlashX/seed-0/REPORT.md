# MolHands paired model-edit experiment

Run: `MH-20261218T025042Z-model`

Model: `GLM-4-FlashX`

Tasks: 40; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 10/40 | 25.0% | 29 | 1 | 0 | 0 | 40 | 30626 | ¥0.003063 |
| checked | 9/40 | 22.5% | 2 | 29 | 0 | 0 | 69 | 56134 | ¥0.005613 |
| rdkit_code | 0/40 | 0.0% | 0 | 40 | 0 | 0 | 80 | 62295 | ¥0.006230 |
| rdkit_mcp | 40/40 | 100.0% | 0 | 0 | 0 | 0 | 40 | 43708 | ¥0.004371 |
| typed_tools | 40/40 | 100.0% | 0 | 0 | 0 | 0 | 40 | 56860 | ¥0.005686 |
| molhands | 40/40 | 100.0% | 0 | 0 | 0 | 0 | 40 | 58238 | ¥0.005824 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | atom_edit | 10/40 | 25.0% | {"invalid": 1, "success": 10, "valid_but_wrong": 29} |
| checked | atom_edit | 9/40 | 22.5% | {"invalid": 29, "success": 9, "valid_but_wrong": 2} |
| rdkit_code | atom_edit | 0/40 | 0.0% | {"invalid": 40} |
| rdkit_mcp | atom_edit | 40/40 | 100.0% | {"success": 40} |
| typed_tools | atom_edit | 40/40 | 100.0% | {"success": 40} |
| molhands | atom_edit | 40/40 | 100.0% | {"success": 40} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| checked | 29 | 0 | 0 | 0 | N/A |
| rdkit_code | 40 | 0 | 0 | 0 | N/A |
| rdkit_mcp | 0 | 0 | 0 | 0 | N/A |
| typed_tools | 0 | 0 | 0 | 0 | N/A |
| molhands | 0 | 0 | 0 | 0 | N/A |

## Provenance

- Prompt version: `molhands-edit-model-v1.6`.
- Task-set SHA-256: `f15a1e51c5969a0809eca343f937fec00a5be8164cf5fa6c82fedb6880554ab9`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
