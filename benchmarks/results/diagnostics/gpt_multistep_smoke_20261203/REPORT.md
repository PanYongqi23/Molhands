# MolHands paired model-edit experiment

Run: `MH-20261203T020646Z-model`

Model: `gpt-5.6-luna`

Tasks: 1; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 0/1 | 0.0% | 1 | 0 | 0 | 0 | 1 | 1458 | N/A |
| checked | 0/1 | 0.0% | 1 | 0 | 0 | 0 | 1 | 1497 | N/A |
| rdkit_code | 0/1 | 0.0% | 1 | 0 | 0 | 0 | 1 | 1779 | N/A |
| rdkit_mcp | 0/1 | 0.0% | 1 | 0 | 0 | 0 | 1 | 1669 | N/A |
| molhands | 1/1 | 100.0% | 0 | 0 | 0 | 0 | 4 | 8864 | N/A |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | multistep | 0/1 | 0.0% | {"valid_but_wrong": 1} |
| checked | multistep | 0/1 | 0.0% | {"valid_but_wrong": 1} |
| rdkit_code | multistep | 0/1 | 0.0% | {"valid_but_wrong": 1} |
| rdkit_mcp | multistep | 0/1 | 0.0% | {"valid_but_wrong": 1} |
| molhands | multistep | 1/1 | 100.0% | {"success": 1} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| checked | 0 | 0 | 0 | 0 | N/A |
| rdkit_code | 0 | 0 | 0 | 0 | N/A |
| rdkit_mcp | 0 | 0 | 0 | 0 | N/A |
| molhands | 1 | 1 | 1 | 1 | 100.0% |

## Provenance

- Prompt version: `molhands-edit-model-v1.5`.
- Task-set SHA-256: `01180120aae45f0193239b36e0457c1de16a31caf35e2a5af4d97f971f37c43f`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
