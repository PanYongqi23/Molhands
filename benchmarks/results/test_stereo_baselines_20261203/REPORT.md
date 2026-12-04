# MolHands benchmark baseline validation

Tasks: 15

| baseline | success | rate | valid but wrong | invalid | wrong rejection |
| --- | ---: | ---: | ---: | ---: | ---: |
| parent | 0/15 | 0.0% | 10 | 0 | 5 |
| oracle | 15/15 | 100.0% | 0 | 0 | 0 |
| shuffled | 0/15 | 0.0% | 10 | 0 | 5 |
| invalid | 0/15 | 0.0% | 0 | 10 | 5 |
| molhands_direct | 15/15 | 100.0% | 0 | 0 | 0 |

The oracle and direct-operation baselines validate that every
task is executable and that its scoring rule accepts the intended result.
The parent, shuffled, and invalid baselines provide negative controls.
