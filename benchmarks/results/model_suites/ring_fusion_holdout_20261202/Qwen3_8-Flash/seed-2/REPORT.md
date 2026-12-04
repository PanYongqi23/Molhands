# MolHands paired model-edit experiment

Run: `MH-20261202T092125Z-model`

Model: `Qwen3.8-Flash`

Tasks: 12; temperature: 0.0; seed: `2`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 0/12 | 0.0% | 6 | 6 | 0 | 0 | 12 | 22856 | ¥0.024752 |
| checked | 0/12 | 0.0% | 2 | 10 | 0 | 0 | 18 | 34572 | ¥0.037159 |
| rdkit_code | 0/12 | 0.0% | 2 | 1 | 0 | 9 | 25 | 74172 | ¥0.100346 |
| rdkit_mcp | 0/12 | 0.0% | 9 | 3 | 0 | 0 | 18 | 39276 | ¥0.039936 |
| molhands | 12/12 | 100.0% | 0 | 0 | 0 | 0 | 12 | 31497 | ¥0.032535 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | fused_ring | 0/12 | 0.0% | {"invalid": 6, "valid_but_wrong": 6} |
| checked | fused_ring | 0/12 | 0.0% | {"invalid": 10, "valid_but_wrong": 2} |
| rdkit_code | fused_ring | 0/12 | 0.0% | {"failed": 9, "invalid": 1, "valid_but_wrong": 2} |
| rdkit_mcp | fused_ring | 0/12 | 0.0% | {"invalid": 3, "valid_but_wrong": 9} |
| molhands | fused_ring | 12/12 | 100.0% | {"success": 12} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| checked | 5 | 0 | 0 | 0 | N/A |
| rdkit_code | 1 | 0 | 0 | 0 | N/A |
| rdkit_mcp | 3 | 0 | 0 | 0 | N/A |
| molhands | 0 | 0 | 0 | 0 | N/A |

## Provenance

- Prompt version: `molhands-edit-model-v1.4`.
- Task-set SHA-256: `75643d7bcb97c2b91fecf48cbd4f39b9c7b23a84a1e4545a989dd67975af51c9`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
