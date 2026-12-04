# All-feature model coverage

Tasks: 70
Task-set SHA-256: `3814afa1d7994f4d1b0a35c8f5463569b140790a7b902161cde3f76cd54915b6`

## MolHands by task family

| Model | Atom | Bond | Replace | Reject | Fusion | Stereo | Multistep | Overall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | 7/7 | 7/7 | 7/7 | 7/7 | 12/12 | 15/15 | 15/15 | 70/70 |
| `GLM-4-FlashX` | 7/7 | 7/7 | 7/7 | 7/7 | 12/12 | 15/15 | 5/15 | 60/70 |
| `Qwen3.8-Flash` | 7/7 | 7/7 | 7/7 | 7/7 | 12/12 | 15/15 | 15/15 | 70/70 |
| `gpt-5.5` | 7/7 | 7/7 | 7/7 | 7/7 | 12/12 | 15/15 | 14/15 | 69/70 |
| `gpt-5.6-luna` | 7/7 | 7/7 | 7/7 | 7/7 | 12/12 | 15/15 | 12/15 | 67/70 |

## All arms

| Model | Freeform | Checked | RDKit code | Generic MCP | MolHands |
| --- | ---: | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | 19/70 | 21/70 | 42/70 | 37/70 | 70/70 |
| `GLM-4-FlashX` | 7/70 | 7/70 | 3/70 | 24/70 | 60/70 |
| `Qwen3.8-Flash` | 30/70 | 30/70 | 39/70 | 37/70 | 70/70 |
| `gpt-5.5` | 51/70 | 49/70 | 51/70 | 42/70 | 69/70 |
| `gpt-5.6-luna` | 47/70 | 50/70 | 45/70 | 48/70 | 67/70 |

## Ring fusion by arm

| Model | Freeform | Checked | RDKit code | Generic MCP | MolHands |
| --- | ---: | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | 0/12 | 0/12 | 4/12 | 0/12 | 12/12 |
| `GLM-4-FlashX` | 0/12 | 0/12 | 0/12 | 0/12 | 12/12 |
| `Qwen3.8-Flash` | 0/12 | 0/12 | 0/12 | 0/12 | 12/12 |
| `gpt-5.5` | 6/12 | 6/12 | 8/12 | 0/12 | 12/12 |
| `gpt-5.6-luna` | 3/12 | 4/12 | 4/12 | 6/12 | 12/12 |

## Stereochemistry by arm

| Model | Freeform | Checked | RDKit code | Generic MCP | MolHands |
| --- | ---: | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | 8/15 | 9/15 | 10/15 | 8/15 | 15/15 |
| `GLM-4-FlashX` | 2/15 | 2/15 | 0/15 | 1/15 | 15/15 |
| `Qwen3.8-Flash` | 7/15 | 7/15 | 7/15 | 9/15 | 15/15 |
| `gpt-5.5` | 9/15 | 10/15 | 10/15 | 11/15 | 15/15 |
| `gpt-5.6-luna` | 10/15 | 10/15 | 10/15 | 10/15 | 15/15 |

## Multistep by arm

| Model | Freeform | Checked | RDKit code | Generic MCP | MolHands |
| --- | ---: | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | 0/15 | 0/15 | 10/15 | 4/15 | 15/15 |
| `GLM-4-FlashX` | 4/15 | 4/15 | 0/15 | 1/15 | 5/15 |
| `Qwen3.8-Flash` | 7/15 | 7/15 | 13/15 | 0/15 | 15/15 |
| `gpt-5.5` | 11/15 | 11/15 | 12/15 | 3/15 | 14/15 |
| `gpt-5.6-luna` | 11/15 | 11/15 | 11/15 | 4/15 | 12/15 |

Every listed model has five arms across all seven task families.
This covers local atom/bond/replacement edits, safe rejection,
template-edge ring fusion, tetrahedral stereochemistry, and
two/three-step candidate chaining.
