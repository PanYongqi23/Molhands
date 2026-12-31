# MolHands paired model-edit experiment

Run: `MH-20261217T062328Z-model`

Model: `Qwen3.8-Flash`

Tasks: 18; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 0/18 | 0.0% | 1 | 17 | 0 | 0 | 19 | 29294 | ¥0.032277 |
| rdkit_code | 1/18 | 5.6% | 2 | 5 | 0 | 10 | 34 | 87770 | ¥0.119927 |
| rdkit_mcp | 0/18 | 0.0% | 8 | 10 | 0 | 0 | 39 | 61721 | ¥0.062980 |
| molhands | 18/18 | 100.0% | 0 | 0 | 0 | 0 | 18 | 41708 | ¥0.043211 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | fused_ring | 0/18 | 0.0% | {"invalid": 17, "valid_but_wrong": 1} |
| rdkit_code | fused_ring | 1/18 | 5.6% | {"failed": 10, "invalid": 5, "success": 1, "valid_but_wrong": 2} |
| rdkit_mcp | fused_ring | 0/18 | 0.0% | {"invalid": 10, "valid_but_wrong": 8} |
| molhands | fused_ring | 18/18 | 100.0% | {"success": 18} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| rdkit_code | 4 | 1 | 0 | 0 | N/A |
| rdkit_mcp | 11 | 0 | 0 | 0 | N/A |
| molhands | 0 | 0 | 0 | 0 | N/A |

## Provenance

- Prompt version: `molhands-edit-model-v1.5`.
- Task-set SHA-256: `0b6565ed1d008b27b4205955df4f492d27af6906af90ce8ae624074415778132`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
