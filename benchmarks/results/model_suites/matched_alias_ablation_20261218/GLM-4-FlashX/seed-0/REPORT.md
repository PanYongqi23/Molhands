# MolHands paired model-edit experiment

Run: `MH-20261218T025335Z-model`

Model: `GLM-4-FlashX`

Tasks: 24; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| molhands_no_lineage | 0/24 | 0.0% | 0 | 0 | 0 | 24 | 96 | 162336 | ¥0.016234 |
| typed_tools | 0/24 | 0.0% | 0 | 0 | 0 | 24 | 96 | 163104 | ¥0.016310 |
| molhands | 0/24 | 0.0% | 0 | 0 | 0 | 24 | 96 | 170225 | ¥0.017023 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| molhands_no_lineage | multistep | 0/24 | 0.0% | {"failed": 24} |
| typed_tools | multistep | 0/24 | 0.0% | {"failed": 24} |
| molhands | multistep | 0/24 | 0.0% | {"failed": 24} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| molhands_no_lineage | 24 | 0 | 24 | 0 | 0.0% |
| typed_tools | 24 | 0 | 24 | 0 | 0.0% |
| molhands | 24 | 0 | 24 | 0 | 0.0% |

## Provenance

- Prompt version: `molhands-edit-model-v1.6`.
- Task-set SHA-256: `8824e8bf04d8e761cbb5deb64e980e43e511957821219771be213ced10323271`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
