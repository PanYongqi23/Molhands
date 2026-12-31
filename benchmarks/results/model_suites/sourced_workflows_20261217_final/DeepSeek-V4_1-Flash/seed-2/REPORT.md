# MolHands paired model-edit experiment

Run: `MH-20261215T044807Z-model`

Model: `DeepSeek-V4.1-Flash`

Tasks: 3; temperature: 0.0; seed: `2`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 3/3 | 100.0% | 0 | 0 | 0 | 0 | 3 | 11920 | ¥0.012246 |
| rdkit_mcp | 3/3 | 100.0% | 0 | 0 | 0 | 0 | 3 | 12660 | ¥0.012857 |
| molhands | 3/3 | 100.0% | 0 | 0 | 0 | 0 | 3 | 13750 | ¥0.013903 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | atom_edit | 1/1 | 100.0% | {"success": 1} |
| freeform | stereo_edit | 1/1 | 100.0% | {"success": 1} |
| freeform | substructure_replace | 1/1 | 100.0% | {"success": 1} |
| rdkit_mcp | atom_edit | 1/1 | 100.0% | {"success": 1} |
| rdkit_mcp | stereo_edit | 1/1 | 100.0% | {"success": 1} |
| rdkit_mcp | substructure_replace | 1/1 | 100.0% | {"success": 1} |
| molhands | atom_edit | 1/1 | 100.0% | {"success": 1} |
| molhands | stereo_edit | 1/1 | 100.0% | {"success": 1} |
| molhands | substructure_replace | 1/1 | 100.0% | {"success": 1} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| rdkit_mcp | 0 | 0 | 0 | 0 | N/A |
| molhands | 0 | 0 | 0 | 0 | N/A |

## Provenance

- Prompt version: `molhands-edit-model-v1.5`.
- Task-set SHA-256: `50e0904b9eb8e1c98a07417da449d526b0451ae339b87b72f36d4ace50a09418`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
