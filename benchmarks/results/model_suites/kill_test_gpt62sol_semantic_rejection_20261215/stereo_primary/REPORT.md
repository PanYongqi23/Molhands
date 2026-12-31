# MolHands paired model-edit experiment

Run: `MH-20261215T063039Z-replay`

Model: `gpt-6.2-sol`

Tasks: 15; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| checked | 15/15 | 100.0% | 0 | 0 | 0 | 0 | 16 | 22098 | N/A |
| freeform | 14/15 | 93.3% | 0 | 0 | 1 | 0 | 15 | 21252 | N/A |
| molhands | 15/15 | 100.0% | 0 | 0 | 0 | 0 | 20 | 36709 | N/A |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| checked | stereo_edit | 15/15 | 100.0% | {"success": 15} |
| freeform | stereo_edit | 14/15 | 93.3% | {"success": 14, "wrong_rejection": 1} |
| molhands | stereo_edit | 15/15 | 100.0% | {"success": 15} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| checked | 1 | 1 | 0 | 0 | N/A |
| freeform | 0 | 0 | 0 | 0 | N/A |
| molhands | 5 | 5 | 5 | 0 | 0.0% |

## Provenance

- Prompt version: `molhands-edit-model-v1.5`.
- Task-set SHA-256: `7dd3ee2e042dbb8db56bc0e9f59b2b6f33e7210aaccb76d8efcf1d98b5acdc0a`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
