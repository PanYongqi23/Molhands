# MolHands paired model-edit experiment

Run: `MH-20261217T091008Z-model`

Model: `GLM-4-FlashX`

Tasks: 24; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| rdkit_code | 0/24 | 0.0% | 0 | 16 | 0 | 8 | 55 | 81019 | ¥0.008102 |
| molhands | 0/24 | 0.0% | 0 | 0 | 0 | 24 | 96 | 170099 | ¥0.017010 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| rdkit_code | multistep | 0/24 | 0.0% | {"failed": 8, "invalid": 16} |
| molhands | multistep | 0/24 | 0.0% | {"failed": 24} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| rdkit_code | 18 | 0 | 0 | 0 | N/A |
| molhands | 24 | 0 | 24 | 0 | 0.0% |

## Provenance

- Prompt version: `molhands-edit-model-v1.6`.
- Task-set SHA-256: `8824e8bf04d8e761cbb5deb64e980e43e511957821219771be213ced10323271`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
