# MolHands paired model-edit experiment

Run: `MH-20261215T063042Z-replay`

Model: `gpt-6.2-sol`

Tasks: 15; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| checked | 0/15 | 0.0% | 0 | 15 | 0 | 0 | 15 | 14957 | N/A |
| freeform | 0/15 | 0.0% | 0 | 15 | 0 | 0 | 15 | 14801 | N/A |
| molhands | 15/15 | 100.0% | 0 | 0 | 0 | 0 | 34 | 55311 | N/A |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| checked | multistep | 0/15 | 0.0% | {"invalid": 15} |
| freeform | multistep | 0/15 | 0.0% | {"invalid": 15} |
| molhands | multistep | 15/15 | 100.0% | {"success": 15} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| checked | 0 | 0 | 0 | 0 | N/A |
| freeform | 0 | 0 | 0 | 0 | N/A |
| molhands | 0 | 0 | 0 | 0 | N/A |

## Provenance

- Prompt version: `molhands-edit-model-v1.5`.
- Task-set SHA-256: `22b56f4dea3a2e2bf2ca65031f129f1aff7b0645f64dad0946d66177b9d97336`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
