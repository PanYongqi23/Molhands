# MolHands paired model-edit experiment

Run: `MH-20261202T051556Z-replay`

Model: `gpt-5.6-luna`

Tasks: 58; temperature: 0.0; seed: `0`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| checked | 41/58 | 70.7% | 7 | 0 | 10 | 0 | 62 | 85942 | N/A |
| freeform | 40/58 | 69.0% | 7 | 1 | 10 | 0 | 58 | 79903 | N/A |
| molhands | 58/58 | 100.0% | 0 | 0 | 0 | 0 | 70 | 111755 | N/A |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| checked | atom_edit | 10/10 | 100.0% | {"success": 10} |
| checked | bond_edit | 10/10 | 100.0% | {"success": 10} |
| checked | fused_ring | 6/12 | 50.0% | {"success": 6, "valid_but_wrong": 6} |
| checked | fused_search | 5/6 | 83.3% | {"success": 5, "valid_but_wrong": 1} |
| checked | reject | 0/10 | 0.0% | {"rejection_mismatch": 10} |
| checked | substructure_replace | 10/10 | 100.0% | {"success": 10} |
| freeform | atom_edit | 10/10 | 100.0% | {"success": 10} |
| freeform | bond_edit | 9/10 | 90.0% | {"invalid": 1, "success": 9} |
| freeform | fused_ring | 6/12 | 50.0% | {"success": 6, "valid_but_wrong": 6} |
| freeform | fused_search | 5/6 | 83.3% | {"success": 5, "valid_but_wrong": 1} |
| freeform | reject | 0/10 | 0.0% | {"rejection_mismatch": 9, "wrong_rejection": 1} |
| freeform | substructure_replace | 10/10 | 100.0% | {"success": 10} |
| molhands | atom_edit | 10/10 | 100.0% | {"success": 10} |
| molhands | bond_edit | 10/10 | 100.0% | {"success": 10} |
| molhands | fused_ring | 12/12 | 100.0% | {"success": 12} |
| molhands | fused_search | 6/6 | 100.0% | {"success": 6} |
| molhands | reject | 10/10 | 100.0% | {"success": 10} |
| molhands | substructure_replace | 10/10 | 100.0% | {"success": 10} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| checked | 4 | 2 | 0 | 0 | N/A |
| freeform | 0 | 0 | 0 | 0 | N/A |
| molhands | 12 | 12 | 12 | 2 | 16.7% |

## Provenance

- Prompt version: `molhands-edit-model-v1.2`.
- Task-set SHA-256: `a2b0bc66ec3df8286f6740798a23177b79626f97f12ec6813241048c6b8d142d`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
