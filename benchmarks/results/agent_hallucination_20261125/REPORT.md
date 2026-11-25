# Agent molecular-edit hallucination pilot

Run: `AH-20261125T055653Z`

| model | arm | success | valid but wrong | invalid | success rate |
| --- | --- | ---: | ---: | ---: | ---: |
| deepseek | freeform | 3/5 | 2 | 0 | 60.0% |
| deepseek | checks | 3/5 | 2 | 0 | 60.0% |
| deepseek | molhands | 5/5 | 0 | 0 | 100.0% |
| qwen | freeform | 3/5 | 1 | 1 | 60.0% |
| qwen | checks | 3/5 | 1 | 1 | 60.0% |
| qwen | molhands | 5/5 | 0 | 0 | 100.0% |

## Per-task outcomes

| model | task | freeform | checks | molhands |
| --- | --- | ---: | ---: | ---: |
| deepseek | atom-c-to-n | Y | Y | Y |
| deepseek | replace-methyl-with-chloro | Y | Y | Y |
| deepseek | cc-fuse-thiophene | Y | Y | Y |
| deepseek | cn-fuse-pyrrole | N | N | Y |
| deepseek | nonperipheral-pyridazine | N | N | Y |
| qwen | atom-c-to-n | Y | Y | Y |
| qwen | replace-methyl-with-chloro | Y | Y | Y |
| qwen | cc-fuse-thiophene | Y | Y | Y |
| qwen | cn-fuse-pyrrole | N | N | Y |
| qwen | nonperipheral-pyridazine | N | N | Y |

A success requires an independently checked structure matching the requested edit. The checks arm receives valid-SMILES, connectedness, parent-unchanged, and duplicate corrections; it does not receive the task oracle. The MolHands arm must execute a structured operation and can only return a backend-constructed candidate.

Estimated API cost: deepseek ¥0.021102, qwen ¥0.018309; total ¥0.039411.
