# MolHands paired model-edit experiment

Run: `MH-20261218T024652Z-model`

Model: `GLM-4-FlashX`

Tasks: 90; temperature: 0.0; seed: `2`

## Overall

| arm | semantic success | rate | valid but wrong | invalid | rejection errors | failed | calls | tokens | cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| typed_tools | 65/90 | 72.2% | 1 | 0 | 0 | 24 | 162 | 334388 | ¥0.033439 |
| molhands | 55/90 | 61.1% | 11 | 0 | 0 | 24 | 164 | 348700 | ¥0.034870 |

## By task family

| arm | family | semantic success | rate | status |
| --- | --- | ---: | ---: | --- |
| typed_tools | atom_edit | 16/16 | 100.0% | {"success": 16} |
| typed_tools | bond_edit | 16/16 | 100.0% | {"success": 16} |
| typed_tools | fused_ring | 18/18 | 100.0% | {"success": 18} |
| typed_tools | multistep | 0/24 | 0.0% | {"failed": 24} |
| typed_tools | substructure_replace | 15/16 | 93.8% | {"success": 15, "valid_but_wrong": 1} |
| molhands | atom_edit | 16/16 | 100.0% | {"success": 16} |
| molhands | bond_edit | 16/16 | 100.0% | {"success": 16} |
| molhands | fused_ring | 18/18 | 100.0% | {"success": 18} |
| molhands | multistep | 0/24 | 0.0% | {"failed": 24} |
| molhands | substructure_replace | 5/16 | 31.2% | {"success": 5, "valid_but_wrong": 11} |

## Recovery

| arm | tasks with corrections | successful after correction | tool errors | recovered tool calls | tool recovery rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| typed_tools | 24 | 0 | 24 | 0 | 0.0% |
| molhands | 24 | 0 | 24 | 0 | 0.0% |

## Provenance

- Prompt version: `molhands-edit-model-v1.6`.
- Task-set SHA-256: `314750eb01e841d5a43800ea30579c432d504c696cca1522b62d2526b8d452b9`.
- Network retries per call: 3.
- Maximum semantic corrections: 2.
- Raw prompts and responses are in `results.json`; one call per line is also available in `model_calls.jsonl`.
- The model context never contains the task oracle, expected SMILES, or hidden operation arguments.
- A missing cash value means the endpoint did not provide a known per-token price; token usage is still recorded.
