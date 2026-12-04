# MolHands paired model-edit experiment

Run: `MH-20261202T091922Z-model`

Model: `Qwen3.8-Flash`

Tasks: 12; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 0/12 | 0.0% | 5 | 7 | 0 | 0 | 13 | 25976 | ¥0.028586 |
| checked | 0/12 | 0.0% | 1 | 11 | 0 | 0 | 19 | 38010 | ¥0.041020 |
| rdkit_code | 1/12 | 8.3% | 2 | 0 | 0 | 9 | 24 | 75107 | ¥0.102968 |
| rdkit_mcp | 0/12 | 0.0% | 11 | 1 | 0 | 0 | 14 | 28971 | ¥0.029462 |
| molhands | 12/12 | 100.0% | 0 | 0 | 0 | 0 | 12 | 31500 | ¥0.032543 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | fused_ring | 0/12 | 0.0% | {"invalid": 7, "valid_but_wrong": 5} |
| checked | fused_ring | 0/12 | 0.0% | {"invalid": 11, "valid_but_wrong": 1} |
| rdkit_code | fused_ring | 1/12 | 8.3% | {"failed": 9, "success": 1, "valid_but_wrong": 2} |
| rdkit_mcp | fused_ring | 0/12 | 0.0% | {"invalid": 1, "valid_but_wrong": 11} |
| molhands | fused_ring | 12/12 | 100.0% | {"success": 12} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| checked | 5 | 0 | 0 | 0 | N/A |
| rdkit_code | 0 | 0 | 0 | 0 | N/A |
| rdkit_mcp | 1 | 0 | 0 | 0 | N/A |
| molhands | 0 | 0 | 0 | 0 | N/A |

## Provenance

- Prompt version: `molhands-edit-model-v1.4`.
- Task-set SHA-256: `75643d7bcb97c2b91fecf48cbd4f39b9c7b23a84a1e4545a989dd67975af51c9`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
