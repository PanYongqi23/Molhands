# MolHands publication analysis

Tasks: 24.

Confidence intervals use deterministic bootstrap over parent-structure cluster units (n=4000). Repeated seeds remain inside their task cluster and are not treated as independent replications.

## Semantic success

| model | arm | success | rate | cluster-bootstrap 95% CI |
| --- | --- | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | `typed_tools` | 24/24 | 100.0% | 100.0%--100.0% |
| `DeepSeek-V4.1-Flash` | `molhands_no_lineage` | 24/24 | 100.0% | 100.0%--100.0% |
| `DeepSeek-V4.1-Flash` | `molhands` | 13/24 | 54.2% | 41.7%--66.7% |
| `GLM-4-FlashX` | `typed_tools` | 0/24 | 0.0% | 0.0%--0.0% |
| `GLM-4-FlashX` | `molhands_no_lineage` | 0/24 | 0.0% | 0.0%--0.0% |
| `GLM-4-FlashX` | `molhands` | 0/24 | 0.0% | 0.0%--0.0% |
| `Qwen3.8-Flash` | `typed_tools` | 24/24 | 100.0% | 100.0%--100.0% |
| `Qwen3.8-Flash` | `molhands_no_lineage` | 24/24 | 100.0% | 100.0%--100.0% |
| `Qwen3.8-Flash` | `molhands` | 24/24 | 100.0% | 100.0%--100.0% |

## Molecular complexity

Tasks are stratified by the maximum heavy-atom count across their frozen parent structures. This is a post hoc descriptive analysis: atom count is correlated with task family and is not treated as a causal intervention.

| parent heavy atoms | tasks | free-form | RDKit code | generic RDKit MCP | MolHands | MolHands - MCP |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| <=6 | 24 | N/A | N/A | N/A | 37/72 (51.4%) | N/A |
| 7--14 | 0 | N/A | N/A | N/A | N/A | N/A |
| 15--54 | 0 | N/A | N/A | N/A | N/A | N/A |
| >=55 | 0 | N/A | N/A | N/A | N/A | N/A |
| all | 24 | N/A | N/A | N/A | 37/72 (51.4%) | N/A |

### Size-controlled local-edit view

The following view fixes the operation families to atom edits, bond edits, substructure replacement, and safe rejection, allowing parent size to be compared without the matrix's larger fused-ring and multi-step clusters.

| parent heavy atoms | tasks | free-form | RDKit code | generic RDKit MCP | MolHands | MolHands - free-form |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 3--10 | 0 | N/A | N/A | N/A | N/A | N/A |
| 11--30 | 0 | N/A | N/A | N/A | N/A | N/A |
| 31--80 | 0 | N/A | N/A | N/A | N/A | N/A |
| 81--140 | 0 | N/A | N/A | N/A | N/A | N/A |

## Claim-structure consistency

A claimed-edit run is a structured submission that explicitly states a change. `parent unchanged` means the submitted canonical structure is still the parent despite that claim.

| model | arm | explicit claims | claimed, parent unchanged | rate among claims |
| --- | --- | ---: | ---: | ---: |

## Paired contract ablations

Positive values favor full MolHands. Clusters are resampled with replacement; the confidence interval describes variation across parent structures in this frozen set.

| model | comparison | joined evaluations | difference | 95% CI | full only | comparison only |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | `typed_tools` | 24 | -45.8% | -58.3%---33.3% | 0 | 11 |
| `DeepSeek-V4.1-Flash` | `molhands_no_lineage` | 24 | -45.8% | -58.3%---33.3% | 0 | 11 |
| `GLM-4-FlashX` | `typed_tools` | 24 | +0.0% | +0.0%--+0.0% | 0 | 0 |
| `GLM-4-FlashX` | `molhands_no_lineage` | 24 | +0.0% | +0.0%--+0.0% | 0 | 0 |
| `Qwen3.8-Flash` | `typed_tools` | 24 | +0.0% | +0.0%--+0.0% | 0 | 0 |
| `Qwen3.8-Flash` | `molhands_no_lineage` | 24 | +0.0% | +0.0%--+0.0% | 0 | 0 |

## Resource use

| model | arm | calls | total tokens | cost (CNY) |
| --- | --- | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | `typed_tools` | 120 | 226,457 | ¥0.230 |
| `DeepSeek-V4.1-Flash` | `molhands_no_lineage` | 120 | 226,076 | ¥0.230 |
| `DeepSeek-V4.1-Flash` | `molhands` | 120 | 243,297 | ¥0.249 |
| `GLM-4-FlashX` | `typed_tools` | 96 | 163,104 | ¥0.016 |
| `GLM-4-FlashX` | `molhands_no_lineage` | 96 | 162,336 | ¥0.016 |
| `GLM-4-FlashX` | `molhands` | 96 | 170,225 | ¥0.017 |
| `Qwen3.8-Flash` | `typed_tools` | 120 | 214,509 | ¥0.219 |
| `Qwen3.8-Flash` | `molhands_no_lineage` | 120 | 213,000 | ¥0.217 |
| `Qwen3.8-Flash` | `molhands` | 120 | 238,473 | ¥0.246 |
