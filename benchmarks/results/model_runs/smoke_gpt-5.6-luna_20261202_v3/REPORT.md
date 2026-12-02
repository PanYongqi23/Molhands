# MolHands paired model-edit experiment

Run: `MH-20261202T042342Z-model`

Model: `gpt-5.6-luna`

Tasks: 1; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 1/1 | 100.0% | 0 | 0 | 0 | 0 | 1 | 1122 | N/A |
| checked | 1/1 | 100.0% | 0 | 0 | 0 | 0 | 1 | 1074 | N/A |
| molhands | 1/1 | 100.0% | 0 | 0 | 0 | 0 | 1 | 1344 | N/A |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | atom_edit | 1/1 | 100.0% | {"success": 1} |
| checked | atom_edit | 1/1 | 100.0% | {"success": 1} |
| molhands | atom_edit | 1/1 | 100.0% | {"success": 1} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| checked | 0 | 0 | 0 | 0 | N/A |
| molhands | 0 | 0 | 0 | 0 | N/A |

## Provenance

- Prompt version: `molhands-edit-model-v1.1`.
- Task-set SHA-256: `9f9e104a60c9c70c4624cc58d5706f7a5eb319e34569c3f6fd9787b1ad84e4c1`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
