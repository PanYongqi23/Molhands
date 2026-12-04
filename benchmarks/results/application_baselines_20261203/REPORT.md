# MolHands benchmark baseline validation

Tasks: 12

| baseline | success | rate | valid but wrong | invalid | wrong rejection |
| --- | ---: | ---: | ---: | ---: | ---: |
| parent | 0/12 | 0.0% | 10 | 0 | 2 |
| oracle | 12/12 | 100.0% | 0 | 0 | 0 |
| shuffled | 0/12 | 0.0% | 10 | 0 | 2 |
| invalid | 0/12 | 0.0% | 0 | 10 | 2 |
| molhands_direct | 12/12 | 100.0% | 0 | 0 | 0 |

The oracle and direct-operation baselines validate that every
task is executable and that its scoring rule accepts the intended result.
The parent, shuffled, and invalid baselines provide negative controls.
