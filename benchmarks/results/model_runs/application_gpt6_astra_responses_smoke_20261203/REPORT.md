# MolHands paired model-edit experiment

Run: `MH-20261203T074712Z-model`

Model: `gpt-6-astra`

Tasks: 3; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 3/3 | 100.0% | 0 | 0 | 0 | 0 | 3 | 18436 | N/A |
| rdkit_mcp | 2/3 | 66.7% | 1 | 0 | 0 | 0 | 4 | 28972 | N/A |
| molhands | 3/3 | 100.0% | 0 | 0 | 0 | 0 | 3 | 20281 | N/A |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | atom_edit | 1/1 | 100.0% | {"success": 1} |
| freeform | fused_ring | 1/1 | 100.0% | {"success": 1} |
| freeform | substructure_replace | 1/1 | 100.0% | {"success": 1} |
| rdkit_mcp | atom_edit | 1/1 | 100.0% | {"success": 1} |
| rdkit_mcp | fused_ring | 0/1 | 0.0% | {"valid_but_wrong": 1} |
| rdkit_mcp | substructure_replace | 1/1 | 100.0% | {"success": 1} |
| molhands | atom_edit | 1/1 | 100.0% | {"success": 1} |
| molhands | fused_ring | 1/1 | 100.0% | {"success": 1} |
| molhands | substructure_replace | 1/1 | 100.0% | {"success": 1} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| rdkit_mcp | 1 | 0 | 0 | 0 | N/A |
| molhands | 0 | 0 | 0 | 0 | N/A |

## Provenance

- Prompt version: `molhands-edit-model-v1.5`.
- Task-set SHA-256: `895cf813c5701df56095654b79441b3f26b02f548a066f58cc2c9a0b1c642ada`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
