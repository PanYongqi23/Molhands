# Tetrahedral stereochemistry holdout

Date: 2026-12-03

## Scope

This frozen hidden set tests the stereochemistry operations directly rather
than only observing stereochemical preservation inside another edit.

- Task file: `benchmarks/molhands_bench/data/test_stereo_tasks.jsonl`
- Lock file: `benchmarks/molhands_bench/data/test_stereo_tasks.lock.json`
- File SHA-256:
  `b1ba5f89af4589bf3f571563d9ef4f82ecc606f00863ac308d9db1110601ab7a`
- Tasks: 15
- Exact structure edits: 10
- Safe-rejection tasks: 5

The structure tasks cover direct R-to-S and S-to-R inversion, assignment of an
unassigned potential center to R or S, clearing an assignment, single-center
substrates, D-glucose, quinine, and taxifolin.

The rejection tasks cover inverting or clearing an achiral atom, assigning an
achiral atom, an out-of-range atom index, and requesting an already-present
R configuration.

## Deterministic validation

| Baseline | Semantic success |
| --- | ---: |
| `parent` | 0/15 |
| `oracle` | 15/15 |
| `shuffled` | 0/15 |
| `invalid` | 0/15 |
| `molhands_direct` | 15/15 |

Artifacts:

- `benchmarks/results/test_stereo_baselines_20261203`

## Model coverage

All models previously represented in repository manifests are run on the same
five arms over this set. MolHands scored `15/15` for all five models.

| Model | Freeform | Checked | RDKit code | Generic MCP | MolHands |
| --- | ---: | ---: | ---: | ---: | ---: |
| DeepSeek-V4.1-Flash | 8/15 | 9/15 | 10/15 | 8/15 | 15/15 |
| Qwen3.8-Flash | 7/15 | 7/15 | 7/15 | 9/15 | 15/15 |
| GLM-4-FlashX | 2/15 | 2/15 | 0/15 | 1/15 | 15/15 |
| GPT-5.5 | 9/15 | 10/15 | 10/15 | 11/15 | 15/15 |
| GPT-5.6-Luna | 10/15 | 10/15 | 10/15 | 10/15 | 15/15 |

See [COVERAGE_MATRIX.md](COVERAGE_MATRIX.md) for the complete comparison.

The set evaluates tetrahedral R/S edits only. Double-bond E/Z, axial chirality,
and helical chirality are outside the current hidden matrix.
