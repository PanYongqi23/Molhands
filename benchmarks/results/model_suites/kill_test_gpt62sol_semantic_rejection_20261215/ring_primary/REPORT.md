# MolHands paired model-edit experiment

Run: `MH-20261215T063036Z-replay`

Model: `gpt-6.2-sol`

Tasks: 12; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| checked | 10/12 | 83.3% | 1 | 1 | 0 | 0 | 12 | 27760 | N/A |
| freeform | 10/12 | 83.3% | 1 | 1 | 0 | 0 | 12 | 27928 | N/A |
| molhands | 12/12 | 100.0% | 0 | 0 | 0 | 0 | 12 | 35900 | N/A |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| checked | fused_ring | 10/12 | 83.3% | {"invalid": 1, "success": 10, "valid_but_wrong": 1} |
| freeform | fused_ring | 10/12 | 83.3% | {"invalid": 1, "success": 10, "valid_but_wrong": 1} |
| molhands | fused_ring | 12/12 | 100.0% | {"success": 12} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| checked | 0 | 0 | 0 | 0 | N/A |
| freeform | 0 | 0 | 0 | 0 | N/A |
| molhands | 0 | 0 | 0 | 0 | N/A |

## Provenance

- Prompt version: `molhands-edit-model-v1.5`.
- Task-set SHA-256: `75643d7bcb97c2b91fecf48cbd4f39b9c7b23a84a1e4545a989dd67975af51c9`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
