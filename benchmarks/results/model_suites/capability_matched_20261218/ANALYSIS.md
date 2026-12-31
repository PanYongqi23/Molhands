# MolHands publication analysis

Tasks: 90.

Confidence intervals use deterministic bootstrap over parent-structure cluster units (n=4000). Repeated seeds remain inside their task cluster and are not treated as independent replications.

## Semantic success

| model | arm | success | rate | cluster-bootstrap 95% CI |
| --- | --- | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | `typed_tools` | 270/270 | 100.0% | 100.0%--100.0% |
| `DeepSeek-V4.1-Flash` | `molhands` | 240/270 | 88.9% | 80.7%--96.6% |
| `GLM-4-FlashX` | `typed_tools` | 195/270 | 72.2% | 54.3%--89.7% |
| `GLM-4-FlashX` | `molhands` | 165/270 | 61.1% | 45.6%--76.7% |
| `Qwen3.8-Flash` | `typed_tools` | 270/270 | 100.0% | 100.0%--100.0% |
| `Qwen3.8-Flash` | `molhands` | 270/270 | 100.0% | 100.0%--100.0% |

## Molecular complexity

Tasks are stratified by the maximum heavy-atom count across their frozen parent structures. This is a post hoc descriptive analysis: atom count is correlated with task family and is not treated as a causal intervention.

| parent heavy atoms | tasks | free-form | RDKit code | generic RDKit MCP | MolHands | MolHands - MCP |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| <=6 | 43 | N/A | N/A | N/A | 285/387 (73.6%) | N/A |
| 7--14 | 11 | N/A | N/A | N/A | 90/99 (90.9%) | N/A |
| 15--54 | 19 | N/A | N/A | N/A | 161/171 (94.2%) | N/A |
| >=55 | 17 | N/A | N/A | N/A | 139/153 (90.8%) | N/A |
| all | 90 | N/A | N/A | N/A | 675/810 (83.3%) | N/A |

### Size-controlled local-edit view

The following view fixes the operation families to atom edits, bond edits, substructure replacement, and safe rejection, allowing parent size to be compared without the matrix's larger fused-ring and multi-step clusters.

| parent heavy atoms | tasks | free-form | RDKit code | generic RDKit MCP | MolHands | MolHands - free-form |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 3--10 | 12 | N/A | N/A | N/A | 99/108 (91.7%) | N/A |
| 11--30 | 12 | N/A | N/A | N/A | 104/108 (96.3%) | N/A |
| 31--80 | 12 | N/A | N/A | N/A | 96/108 (88.9%) | N/A |
| 81--140 | 12 | N/A | N/A | N/A | 100/108 (92.6%) | N/A |

## Claim-structure consistency

A claimed-edit run is a structured submission that explicitly states a change. `parent unchanged` means the submitted canonical structure is still the parent despite that claim.

| model | arm | explicit claims | claimed, parent unchanged | rate among claims |
| --- | --- | ---: | ---: | ---: |

## Paired contract ablations

Positive values favor full MolHands. Clusters are resampled with replacement; the confidence interval describes variation across parent structures in this frozen set.

| model | comparison | joined evaluations | difference | 95% CI | full only | comparison only |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | `typed_tools` | 270 | -11.1% | -19.4%---3.4% | 0 | 30 |
| `GLM-4-FlashX` | `typed_tools` | 270 | -11.1% | -17.2%---5.2% | 0 | 30 |
| `Qwen3.8-Flash` | `typed_tools` | 270 | +0.0% | +0.0%--+0.0% | 0 | 0 |

## Resource use

| model | arm | calls | total tokens | cost (CNY) |
| --- | --- | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | `typed_tools` | 558 | 1,212,495 | ¥1.231 |
| `DeepSeek-V4.1-Flash` | `molhands` | 558 | 1,268,247 | ¥1.298 |
| `GLM-4-FlashX` | `typed_tools` | 486 | 1,003,167 | ¥0.100 |
| `GLM-4-FlashX` | `molhands` | 488 | 1,036,013 | ¥0.104 |
| `Qwen3.8-Flash` | `typed_tools` | 558 | 1,154,199 | ¥1.179 |
| `Qwen3.8-Flash` | `molhands` | 558 | 1,235,165 | ¥1.274 |
