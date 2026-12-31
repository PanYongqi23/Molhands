# MolHands paired model-edit experiment

Run: `MH-20261217T062911Z-model`

Model: `GLM-4-FlashX`

Tasks: 18; temperature: 0.0; seed: `2`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 0/18 | 0.0% | 10 | 7 | 0 | 1 | 19 | 30206 | ¥0.003021 |
| rdkit_code | 0/18 | 0.0% | 0 | 16 | 0 | 2 | 37 | 55701 | ¥0.005570 |
| rdkit_mcp | 0/18 | 0.0% | 17 | 1 | 0 | 0 | 20 | 33787 | ¥0.003379 |
| molhands | 18/18 | 100.0% | 0 | 0 | 0 | 0 | 18 | 42141 | ¥0.004214 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | fused_ring | 0/18 | 0.0% | {"failed": 1, "invalid": 7, "valid_but_wrong": 10} |
| rdkit_code | fused_ring | 0/18 | 0.0% | {"failed": 2, "invalid": 16} |
| rdkit_mcp | fused_ring | 0/18 | 0.0% | {"invalid": 1, "valid_but_wrong": 17} |
| molhands | fused_ring | 18/18 | 100.0% | {"success": 18} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| rdkit_code | 16 | 0 | 0 | 0 | N/A |
| rdkit_mcp | 1 | 0 | 0 | 0 | N/A |
| molhands | 0 | 0 | 0 | 0 | N/A |

## Provenance

- Prompt version: `molhands-edit-model-v1.5`.
- Task-set SHA-256: `0b6565ed1d008b27b4205955df4f492d27af6906af90ce8ae624074415778132`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
