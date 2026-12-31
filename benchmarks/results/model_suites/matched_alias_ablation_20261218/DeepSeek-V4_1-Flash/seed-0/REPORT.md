# MolHands paired model-edit experiment

Run: `MH-20261218T025201Z-model`

Model: `DeepSeek-V4.1-Flash`

Tasks: 24; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| molhands_no_lineage | 24/24 | 100.0% | 0 | 0 | 0 | 0 | 120 | 226076 | ¥0.229716 |
| typed_tools | 24/24 | 100.0% | 0 | 0 | 0 | 0 | 120 | 226457 | ¥0.230073 |
| molhands | 13/24 | 54.2% | 11 | 0 | 0 | 0 | 120 | 243297 | ¥0.249391 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| molhands_no_lineage | multistep | 24/24 | 100.0% | {"success": 24} |
| typed_tools | multistep | 24/24 | 100.0% | {"success": 24} |
| molhands | multistep | 13/24 | 54.2% | {"success": 13, "valid_but_wrong": 11} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| molhands_no_lineage | 0 | 0 | 0 | 0 | N/A |
| typed_tools | 0 | 0 | 0 | 0 | N/A |
| molhands | 0 | 0 | 0 | 0 | N/A |

## Provenance

- Prompt version: `molhands-edit-model-v1.6`.
- Task-set SHA-256: `8824e8bf04d8e761cbb5deb64e980e43e511957821219771be213ced10323271`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
