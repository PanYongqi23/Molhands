# Core multistep edit set

Date: 2026-12-03

## Scope

The core multistep set tests whether a model can carry a verified molecular
candidate through two or three sequential operations:

```text
register or select a parent
  -> operation 1
  -> use returned candidate ID
  -> inspect the new graph
  -> operation 2
  -> optionally inspect and continue
  -> final oracle
```

It deliberately uses only the RDKit core so the task file can be regenerated
and replayed without CReM, MOLCANO, or an API key.

- Task file: `benchmarks/molhands_bench/data/test_multistep_tasks.jsonl`
- Lock file: `benchmarks/molhands_bench/data/test_multistep_tasks.lock.json`
- Tasks: 15
- Two-step tasks: 11
- Three-step tasks: 4
- Operations: atom mutation, substructure replacement, R/S inversion, R/S
  assignment, and stereocenter clearing

The set includes one linear trajectory whose intermediate candidate is already
an S center, one that obtains S by inversion, and one that clears a specified
center before a later graph edit. Oracle structures are stored only after each
step executes through the public candidate API.

## Deterministic validation

| Baseline | Semantic success |
| --- | ---: |
| `parent` | 0/15 |
| `oracle` | 15/15 |
| `shuffled` | 0/15 |
| `invalid` | 0/15 |
| `molhands_direct` | 15/15 |

The direct baseline executes every recorded step using the candidate returned
by the previous step. The parent, shuffled, and invalid controls verify that
the final oracle does not accept an unchanged or unrelated structure.

Artifacts:

- `benchmarks/results/test_multistep_baselines_20261203`

## Model execution

The MolHands model adapter uses a fresh prompt for each step. The context for
step N contains the current candidate inspection, completed actions, and the
remaining step count. It cannot submit a model-authored final SMILES as a
successful MolHands result.

The full all-model run produced:

| Model | Freeform | Checked | RDKit code | Generic MCP | MolHands |
| --- | ---: | ---: | ---: | ---: | ---: |
| DeepSeek-V4.1-Flash | 0/15 | 0/15 | 10/15 | 4/15 | 15/15 |
| Qwen3.8-Flash | 7/15 | 7/15 | 13/15 | 0/15 | 15/15 |
| GLM-4-FlashX | 4/15 | 4/15 | 0/15 | 1/15 | 5/15 |
| GPT-5.5 | 11/15 | 11/15 | 12/15 | 3/15 | 14/15 |
| GPT-5.6-Luna | 11/15 | 11/15 | 11/15 | 4/15 | 12/15 |

GLM's five multistep successes show that the typed-operation layer does not
remove planning failures. See [COVERAGE_MATRIX.md](COVERAGE_MATRIX.md).

This is a core benchmark, not a claim that arbitrary multistep planning is
solved. CReM growth/linking, MOLCANO fusion, recovery from chemically
infeasible branches, and broader synthesis planning belong in later sets.
