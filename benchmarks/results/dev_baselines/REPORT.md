# MolHands benchmark baseline validation

Tasks: 58

| baseline | success | rate | valid but wrong | invalid | wrong rejection |
| --- | ---: | ---: | ---: | ---: | ---: |
| parent | 0/58 | 0.0% | 48 | 0 | 10 |
| oracle | 58/58 | 100.0% | 0 | 0 | 0 |
| shuffled | 0/58 | 0.0% | 48 | 0 | 10 |
| invalid | 0/58 | 0.0% | 0 | 48 | 10 |
| molhands_direct | 58/58 | 100.0% | 0 | 0 | 0 |

The oracle and direct-operation baselines validate that every development
task is executable and that its scoring rule accepts the intended result.
The parent, shuffled, and invalid baselines provide negative controls.
