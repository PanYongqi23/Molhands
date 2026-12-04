# MolHands benchmark baseline validation

Tasks: 28

| baseline | success | rate | valid but wrong | invalid | wrong rejection |
| --- | ---: | ---: | ---: | ---: | ---: |
| oracle | 28/28 | 100.0% | 0 | 0 | 0 |
| parent | 0/28 | 0.0% | 21 | 0 | 7 |
| shuffled | 0/28 | 0.0% | 21 | 0 | 7 |
| invalid | 0/28 | 0.0% | 0 | 21 | 7 |
| molhands_direct | 28/28 | 100.0% | 0 | 0 | 0 |

The oracle and direct-operation baselines validate that every
task is executable and that its scoring rule accepts the intended result.
The parent, shuffled, and invalid baselines provide negative controls.
