# MolHands paired model-edit experiment

Run: `MH-20261217T090907Z-model`

Model: `Qwen3.8-Flash`

Tasks: 24; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| rdkit_code | 11/24 | 45.8% | 11 | 0 | 0 | 2 | 36 | 76773 | ¥0.111157 |
| molhands | 24/24 | 100.0% | 0 | 0 | 0 | 0 | 120 | 238765 | ¥0.246786 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| rdkit_code | multistep | 11/24 | 45.8% | {"failed": 2, "success": 11, "valid_but_wrong": 11} |
| molhands | multistep | 24/24 | 100.0% | {"success": 24} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| rdkit_code | 4 | 2 | 0 | 0 | N/A |
| molhands | 0 | 0 | 0 | 0 | N/A |

## Provenance

- Prompt version: `molhands-edit-model-v1.6`.
- Task-set SHA-256: `8824e8bf04d8e761cbb5deb64e980e43e511957821219771be213ced10323271`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
