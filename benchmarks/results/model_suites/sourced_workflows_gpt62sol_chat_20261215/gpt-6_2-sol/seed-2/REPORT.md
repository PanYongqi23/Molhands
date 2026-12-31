# MolHands paired model-edit experiment

Run: `MH-20261215T035830Z-model`

Model: `gpt-6.2-sol`

Tasks: 3; temperature: 0.0; seed: `2`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 3/3 | 100.0% | 0 | 0 | 0 | 0 | 3 | 10312 | N/A |
| rdkit_mcp | 3/3 | 100.0% | 0 | 0 | 0 | 0 | 3 | 11041 | N/A |
| molhands | 3/3 | 100.0% | 0 | 0 | 0 | 0 | 3 | 11915 | N/A |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | stereo_edit | 1/1 | 100.0% | {"success": 1} |
| freeform | substructure_replace | 2/2 | 100.0% | {"success": 2} |
| rdkit_mcp | stereo_edit | 1/1 | 100.0% | {"success": 1} |
| rdkit_mcp | substructure_replace | 2/2 | 100.0% | {"success": 2} |
| molhands | stereo_edit | 1/1 | 100.0% | {"success": 1} |
| molhands | substructure_replace | 2/2 | 100.0% | {"success": 2} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| rdkit_mcp | 0 | 0 | 0 | 0 | N/A |
| molhands | 0 | 0 | 0 | 0 | N/A |

## Provenance

- Prompt version: `molhands-edit-model-v1.5`.
- Task-set SHA-256: `7dfc962013c719ec04ba0411cfc02645033747aaf9153df3bfdbf3b651eb775c`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
