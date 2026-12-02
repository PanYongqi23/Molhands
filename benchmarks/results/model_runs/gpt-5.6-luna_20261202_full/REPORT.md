# MolHands paired model-edit experiment

Run: `MH-20261202T045754Z-model`

Model: `gpt-5.6-luna`

Tasks: 58; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeform | 38/58 | 65.5% | 7 | 3 | 10 | 0 | 58 | 77538 | N/A |
| checked | 38/58 | 65.5% | 9 | 1 | 10 | 0 | 61 | 86379 | N/A |
| molhands | 56/58 | 96.6% | 0 | 0 | 2 | 0 | 68 | 103918 | N/A |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| freeform | atom_edit | 9/10 | 90.0% | {"invalid": 1, "success": 9} |
| freeform | bond_edit | 8/10 | 80.0% | {"invalid": 2, "success": 8} |
| freeform | fused_ring | 6/12 | 50.0% | {"success": 6, "valid_but_wrong": 6} |
| freeform | fused_search | 5/6 | 83.3% | {"success": 5, "valid_but_wrong": 1} |
| freeform | reject | 0/10 | 0.0% | {"rejection_mismatch": 9, "wrong_rejection": 1} |
| freeform | substructure_replace | 10/10 | 100.0% | {"success": 10} |
| checked | atom_edit | 10/10 | 100.0% | {"success": 10} |
| checked | bond_edit | 8/10 | 80.0% | {"invalid": 1, "success": 8, "valid_but_wrong": 1} |
| checked | fused_ring | 5/12 | 41.7% | {"success": 5, "valid_but_wrong": 7} |
| checked | fused_search | 5/6 | 83.3% | {"success": 5, "valid_but_wrong": 1} |
| checked | reject | 0/10 | 0.0% | {"rejection_mismatch": 10} |
| checked | substructure_replace | 10/10 | 100.0% | {"success": 10} |
| molhands | atom_edit | 10/10 | 100.0% | {"success": 10} |
| molhands | bond_edit | 10/10 | 100.0% | {"success": 10} |
| molhands | fused_ring | 12/12 | 100.0% | {"success": 12} |
| molhands | fused_search | 6/6 | 100.0% | {"success": 6} |
| molhands | reject | 8/10 | 80.0% | {"rejection_mismatch": 2, "success": 8} |
| molhands | substructure_replace | 10/10 | 100.0% | {"success": 10} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| freeform | 0 | 0 | 0 | 0 | N/A |
| checked | 3 | 0 | 0 | 0 | N/A |
| molhands | 10 | 8 | 10 | 0 | 0.0% |

## Provenance

- Prompt version: `molhands-edit-model-v1.1`.
- Task-set SHA-256: `a2b0bc66ec3df8286f6740798a23177b79626f97f12ec6813241048c6b8d142d`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
