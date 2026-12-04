# MolHands paired model-edit experiment

Run: `MH-20261203T015449Z-model`

Model: `gpt-5.6-luna`

Tasks: 1; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 1/1 | 100.0% | 0 | 0 | 0 | 0 | 1 | 2944 | N/A |
| checked | 1/1 | 100.0% | 0 | 0 | 0 | 0 | 1 | 2907 | N/A |
| rdkit_code | 1/1 | 100.0% | 0 | 0 | 0 | 0 | 1 | 2342 | N/A |
| rdkit_mcp | 1/1 | 100.0% | 0 | 0 | 0 | 0 | 1 | 2036 | N/A |
| molhands | 1/1 | 100.0% | 0 | 0 | 0 | 0 | 1 | 2386 | N/A |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | atom_edit | 1/1 | 100.0% | {"success": 1} |
| checked | atom_edit | 1/1 | 100.0% | {"success": 1} |
| rdkit_code | atom_edit | 1/1 | 100.0% | {"success": 1} |
| rdkit_mcp | atom_edit | 1/1 | 100.0% | {"success": 1} |
| molhands | atom_edit | 1/1 | 100.0% | {"success": 1} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| checked | 0 | 0 | 0 | 0 | N/A |
| rdkit_code | 0 | 0 | 0 | 0 | N/A |
| rdkit_mcp | 0 | 0 | 0 | 0 | N/A |
| molhands | 0 | 0 | 0 | 0 | N/A |

## Provenance

- Prompt version: `molhands-edit-model-v1.4`.
- Task-set SHA-256: `1e60ae42d8b8844bb6f1588b5f4370a60eaa59d0f7168dab55105edfa0e3ccfe`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
