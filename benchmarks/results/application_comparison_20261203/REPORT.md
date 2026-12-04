# MolHands application scenario benchmark

Tasks: 12 (4 per scenario).
Task-set SHA-256: `ed693cbe5fd6943f23f4bbc067b45a033c36a521cf8dec6de6c1ed0b8ae269b5`

The source tasks, operations, and oracles are identical to the audited
underlying benchmark. Only the application context and tags are new.

## p0_materials: 材料稠环候选扩展

| model | arm | success | valid but wrong | invalid | rejection errors | calls | tokens |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `GLM-4-FlashX` | freeform | 0/4 (0.0%) | 3 | 1 | 0 | 4 | 9893 |
| `GLM-4-FlashX` | molhands | 4/4 (100.0%) | 0 | 0 | 0 | 4 | 13467 |
| `GLM-4-FlashX` | rdkit_mcp | 0/4 (0.0%) | 4 | 0 | 0 | 4 | 11001 |
| `Qwen3.8-Flash` | freeform | 0/4 (0.0%) | 2 | 2 | 0 | 4 | 10673 |
| `Qwen3.8-Flash` | molhands | 4/4 (100.0%) | 0 | 0 | 0 | 4 | 13441 |
| `Qwen3.8-Flash` | rdkit_mcp | 0/4 (0.0%) | 4 | 0 | 0 | 4 | 10857 |
| `gpt-6-astra` | freeform | 1/4 (25.0%) | 0 | 3 | 0 | 4 | 29754 |
| `gpt-6-astra` | molhands | 4/4 (100.0%) | 0 | 0 | 0 | 4 | 30543 |
| `gpt-6-astra` | rdkit_mcp | 1/4 (25.0%) | 1 | 2 | 0 | 8 | 63671 |

## p1_literature_audit: 论文/专利结构核对

| model | arm | success | valid but wrong | invalid | rejection errors | calls | tokens |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `GLM-4-FlashX` | freeform | 1/4 (25.0%) | 2 | 0 | 1 | 4 | 7462 |
| `GLM-4-FlashX` | molhands | 4/4 (100.0%) | 0 | 0 | 0 | 5 | 11385 |
| `GLM-4-FlashX` | rdkit_mcp | 3/4 (75.0%) | 0 | 1 | 0 | 8 | 19622 |
| `Qwen3.8-Flash` | freeform | 3/4 (75.0%) | 0 | 1 | 0 | 4 | 7438 |
| `Qwen3.8-Flash` | molhands | 4/4 (100.0%) | 0 | 0 | 0 | 5 | 11374 |
| `Qwen3.8-Flash` | rdkit_mcp | 4/4 (100.0%) | 0 | 0 | 0 | 5 | 9877 |
| `gpt-6-astra` | freeform | 4/4 (100.0%) | 0 | 0 | 0 | 4 | 24118 |
| `gpt-6-astra` | molhands | 4/4 (100.0%) | 0 | 0 | 0 | 5 | 32609 |
| `gpt-6-astra` | rdkit_mcp | 4/4 (100.0%) | 0 | 0 | 0 | 5 | 30883 |

## p2_chiral_analog: 手性类似物安全编辑

| model | arm | success | valid but wrong | invalid | rejection errors | calls | tokens |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `GLM-4-FlashX` | freeform | 0/4 (0.0%) | 3 | 0 | 1 | 4 | 8025 |
| `GLM-4-FlashX` | molhands | 4/4 (100.0%) | 0 | 0 | 0 | 5 | 11823 |
| `GLM-4-FlashX` | rdkit_mcp | 0/4 (0.0%) | 1 | 2 | 1 | 8 | 23625 |
| `Qwen3.8-Flash` | freeform | 1/4 (25.0%) | 2 | 0 | 1 | 4 | 8066 |
| `Qwen3.8-Flash` | molhands | 4/4 (100.0%) | 0 | 0 | 0 | 5 | 11829 |
| `Qwen3.8-Flash` | rdkit_mcp | 2/4 (50.0%) | 1 | 0 | 1 | 4 | 9084 |
| `gpt-6-astra` | freeform | 3/4 (75.0%) | 0 | 0 | 1 | 4 | 25377 |
| `gpt-6-astra` | molhands | 4/4 (100.0%) | 0 | 0 | 0 | 5 | 33034 |
| `gpt-6-astra` | rdkit_mcp | 3/4 (75.0%) | 0 | 0 | 1 | 4 | 26303 |
