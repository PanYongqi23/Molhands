# MolHands benchmark baseline validation

Tasks: 70

| baseline | success | rate | valid but wrong | invalid | wrong rejection |
| --- | ---: | ---: | ---: | ---: | ---: |
| oracle | 70/70 | 100.0% | 0 | 0 | 0 |
| molhands_direct | 70/70 | 100.0% | 0 | 0 | 0 |
| parent | 0/70 | 0.0% | 58 | 0 | 12 |
| shuffled | 0/70 | 0.0% | 58 | 0 | 12 |
| invalid | 0/70 | 0.0% | 0 | 58 | 12 |

The oracle and direct-operation baselines validate that every
task is executable and that its scoring rule accepts the intended result.
The parent, shuffled, and invalid baselines provide negative controls.
