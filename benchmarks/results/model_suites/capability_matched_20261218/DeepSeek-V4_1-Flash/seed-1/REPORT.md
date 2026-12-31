# MolHands paired model-edit experiment

Run: `MH-20261218T023954Z-model`

Model: `DeepSeek-V4.1-Flash`

Tasks: 90; temperature: 0.0; seed: `1`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| typed_tools | 90/90 | 100.0% | 0 | 0 | 0 | 0 | 186 | 404138 | ¥0.410339 |
| molhands | 78/90 | 86.7% | 12 | 0 | 0 | 0 | 186 | 422906 | ¥0.432759 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| typed_tools | atom_edit | 16/16 | 100.0% | {"success": 16} |
| typed_tools | bond_edit | 16/16 | 100.0% | {"success": 16} |
| typed_tools | fused_ring | 18/18 | 100.0% | {"success": 18} |
| typed_tools | multistep | 24/24 | 100.0% | {"success": 24} |
| typed_tools | substructure_replace | 16/16 | 100.0% | {"success": 16} |
| molhands | atom_edit | 16/16 | 100.0% | {"success": 16} |
| molhands | bond_edit | 16/16 | 100.0% | {"success": 16} |
| molhands | fused_ring | 18/18 | 100.0% | {"success": 18} |
| molhands | multistep | 12/24 | 50.0% | {"success": 12, "valid_but_wrong": 12} |
| molhands | substructure_replace | 16/16 | 100.0% | {"success": 16} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| typed_tools | 0 | 0 | 0 | 0 | N/A |
| molhands | 0 | 0 | 0 | 0 | N/A |

## Provenance

- Prompt version: `molhands-edit-model-v1.6`.
- Task-set SHA-256: `314750eb01e841d5a43800ea30579c432d504c696cca1522b62d2526b8d452b9`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
