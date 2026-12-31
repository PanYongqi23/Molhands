# MolHands paired model-edit experiment

Run: `MH-20261217T090148Z-model`

Model: `Qwen3.8-Flash`

Tasks: 24; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| rdkit_code | 20/24 | 83.3% | 1 | 0 | 0 | 3 | 43 | 94358 | ¥0.135028 |
| molhands | 24/24 | 100.0% | 0 | 0 | 0 | 0 | 120 | 294655 | ¥0.304233 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| rdkit_code | multistep | 20/24 | 83.3% | {"failed": 3, "success": 20, "valid_but_wrong": 1} |
| molhands | multistep | 24/24 | 100.0% | {"success": 24} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| rdkit_code | 8 | 7 | 0 | 0 | N/A |
| molhands | 0 | 0 | 0 | 0 | N/A |

## Provenance

- Prompt version: `molhands-edit-model-v1.6`.
- Task-set SHA-256: `7fc413e689c00e28ce9048108f5bb40b57a19f6aec156debf460897e6f651b4f`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
