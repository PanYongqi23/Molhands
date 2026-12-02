# MolHands paired model-edit experiment

Run: `MH-20261202T041942Z-replay`

Model: `gpt-5.6-luna`

Tasks: 58; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| checked | 4/5 | 80.0% | 0 | 0 | 1 | 0 | 5 | 6437 | N/A |
| freeform | 4/5 | 80.0% | 0 | 0 | 1 | 0 | 5 | 7117 | N/A |
| molhands | 5/5 | 100.0% | 0 | 0 | 0 | 0 | 6 | 104654 | N/A |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| checked | atom_edit | 1/1 | 100.0% | {"success": 1} |
| checked | bond_edit | 1/1 | 100.0% | {"success": 1} |
| checked | fused_ring | 1/1 | 100.0% | {"success": 1} |
| checked | reject | 0/1 | 0.0% | {"rejection_mismatch": 1} |
| checked | substructure_replace | 1/1 | 100.0% | {"success": 1} |
| freeform | atom_edit | 1/1 | 100.0% | {"success": 1} |
| freeform | bond_edit | 1/1 | 100.0% | {"success": 1} |
| freeform | fused_ring | 1/1 | 100.0% | {"success": 1} |
| freeform | reject | 0/1 | 0.0% | {"rejection_mismatch": 1} |
| freeform | substructure_replace | 1/1 | 100.0% | {"success": 1} |
| molhands | atom_edit | 1/1 | 100.0% | {"success": 1} |
| molhands | bond_edit | 1/1 | 100.0% | {"success": 1} |
| molhands | fused_ring | 1/1 | 100.0% | {"success": 1} |
| molhands | reject | 1/1 | 100.0% | {"success": 1} |
| molhands | substructure_replace | 1/1 | 100.0% | {"success": 1} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| checked | 0 | 0 | 0 | 0 | N/A |
| freeform | 0 | 0 | 0 | 0 | N/A |
| molhands | 1 | 1 | 1 | 0 | 0.0% |

## Provenance

- Prompt version: `molhands-edit-model-v1.1`.
- Task-set SHA-256: `a2b0bc66ec3df8286f6740798a23177b79626f97f12ec6813241048c6b8d142d`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
