# MolHands paired model-edit experiment

Run: `MH-20261217T090226Z-model`

Model: `GLM-4-FlashX`

Tasks: 24; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| rdkit_code | 0/24 | 0.0% | 3 | 17 | 0 | 4 | 46 | 44758 | ¥0.004476 |
| molhands | 8/24 | 33.3% | 5 | 0 | 0 | 11 | 102 | 206009 | ¥0.020601 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| rdkit_code | multistep | 0/24 | 0.0% | {"failed": 4, "invalid": 17, "valid_but_wrong": 3} |
| molhands | multistep | 8/24 | 33.3% | {"failed": 11, "success": 8, "valid_but_wrong": 5} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| rdkit_code | 18 | 0 | 0 | 0 | N/A |
| molhands | 11 | 0 | 11 | 0 | 0.0% |

## Provenance

- Prompt version: `molhands-edit-model-v1.6`.
- Task-set SHA-256: `7fc413e689c00e28ce9048108f5bb40b57a19f6aec156debf460897e6f651b4f`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
