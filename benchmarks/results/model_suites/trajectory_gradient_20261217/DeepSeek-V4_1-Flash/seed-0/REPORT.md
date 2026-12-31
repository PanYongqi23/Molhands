# MolHands paired model-edit experiment

Run: `MH-20261217T090024Z-model`

Model: `DeepSeek-V4.1-Flash`

Tasks: 24; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| rdkit_code | 20/24 | 83.3% | 1 | 1 | 0 | 2 | 46 | 73769 | ¥0.096721 |
| molhands | 20/24 | 83.3% | 0 | 0 | 0 | 4 | 119 | 291319 | ¥0.298488 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| rdkit_code | multistep | 20/24 | 83.3% | {"failed": 2, "invalid": 1, "success": 20, "valid_but_wrong": 1} |
| molhands | multistep | 20/24 | 83.3% | {"failed": 4, "success": 20} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| rdkit_code | 12 | 9 | 0 | 0 | N/A |
| molhands | 6 | 2 | 6 | 2 | 33.3% |

## Provenance

- Prompt version: `molhands-edit-model-v1.6`.
- Task-set SHA-256: `7fc413e689c00e28ce9048108f5bb40b57a19f6aec156debf460897e6f651b4f`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
