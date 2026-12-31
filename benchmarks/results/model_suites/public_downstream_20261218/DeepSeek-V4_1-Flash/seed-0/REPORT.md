# MolHands paired model-edit experiment

Run: `MH-20261218T024802Z-model`

Model: `DeepSeek-V4.1-Flash`

Tasks: 40; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 31/40 | 77.5% | 6 | 3 | 0 | 0 | 40 | 31071 | ¥0.036978 |
| checked | 27/40 | 67.5% | 2 | 11 | 0 | 0 | 45 | 34306 | ¥0.040449 |
| rdkit_code | 38/40 | 95.0% | 2 | 0 | 0 | 0 | 42 | 38144 | ¥0.050500 |
| rdkit_mcp | 37/40 | 92.5% | 3 | 0 | 0 | 0 | 40 | 44847 | ¥0.047382 |
| typed_tools | 40/40 | 100.0% | 0 | 0 | 0 | 0 | 40 | 58079 | ¥0.059239 |
| molhands | 40/40 | 100.0% | 0 | 0 | 0 | 0 | 40 | 59395 | ¥0.061293 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | atom_edit | 31/40 | 77.5% | {"invalid": 3, "success": 31, "valid_but_wrong": 6} |
| checked | atom_edit | 27/40 | 67.5% | {"invalid": 11, "success": 27, "valid_but_wrong": 2} |
| rdkit_code | atom_edit | 38/40 | 95.0% | {"success": 38, "valid_but_wrong": 2} |
| rdkit_mcp | atom_edit | 37/40 | 92.5% | {"success": 37, "valid_but_wrong": 3} |
| typed_tools | atom_edit | 40/40 | 100.0% | {"success": 40} |
| molhands | atom_edit | 40/40 | 100.0% | {"success": 40} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| checked | 5 | 0 | 0 | 0 | N/A |
| rdkit_code | 2 | 2 | 0 | 0 | N/A |
| rdkit_mcp | 0 | 0 | 0 | 0 | N/A |
| typed_tools | 0 | 0 | 0 | 0 | N/A |
| molhands | 0 | 0 | 0 | 0 | N/A |

## Provenance

- Prompt version: `molhands-edit-model-v1.6`.
- Task-set SHA-256: `f15a1e51c5969a0809eca343f937fec00a5be8164cf5fa6c82fedb6880554ab9`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
