# MolHands paired model-edit experiment

Run: `MH-20261218T024930Z-model`

Model: `Qwen3.8-Flash`

Tasks: 40; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 26/40 | 65.0% | 13 | 1 | 0 | 0 | 40 | 29990 | ¥0.035712 |
| checked | 28/40 | 70.0% | 7 | 5 | 0 | 0 | 52 | 40552 | ¥0.048529 |
| rdkit_code | 40/40 | 100.0% | 0 | 0 | 0 | 0 | 43 | 55538 | ¥0.083066 |
| rdkit_mcp | 40/40 | 100.0% | 0 | 0 | 0 | 0 | 40 | 43426 | ¥0.046025 |
| typed_tools | 40/40 | 100.0% | 0 | 0 | 0 | 0 | 40 | 56074 | ¥0.057636 |
| molhands | 40/40 | 100.0% | 0 | 0 | 0 | 0 | 40 | 57753 | ¥0.060192 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | atom_edit | 26/40 | 65.0% | {"invalid": 1, "success": 26, "valid_but_wrong": 13} |
| checked | atom_edit | 28/40 | 70.0% | {"invalid": 5, "success": 28, "valid_but_wrong": 7} |
| rdkit_code | atom_edit | 40/40 | 100.0% | {"success": 40} |
| rdkit_mcp | atom_edit | 40/40 | 100.0% | {"success": 40} |
| typed_tools | atom_edit | 40/40 | 100.0% | {"success": 40} |
| molhands | atom_edit | 40/40 | 100.0% | {"success": 40} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| checked | 9 | 2 | 0 | 0 | N/A |
| rdkit_code | 1 | 1 | 0 | 0 | N/A |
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
