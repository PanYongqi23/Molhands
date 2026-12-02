# MolHands molecular edit benchmark

This package replaces the original five-task pilot with a versioned development
split and executable scoring flow for molecular structure edits.

## Current split

`data/dev_tasks.jsonl` contains 58 generated development tasks:

| Family | Tasks |
| --- | ---: |
| Atom edit | 10 |
| Bond edit | 10 |
| Substructure replacement | 10 |
| Fused-ring construction | 12 |
| Bounded fused-core search | 6 |
| Safe rejection | 10 |

The fused-ring tasks require the optional MOLCANO backend when they are
generated or executed through `molhands_direct`. Loading and scoring the checked
in task file only requires RDKit.

## Task schema

Every task uses `molhands-edit-task.v1` and records:

- task ID, family, difficulty, and split;
- natural-language instruction;
- one or more parent SMILES;
- the intended MolHands operation and arguments;
- an exact, allowed-set, or rejection oracle;
- tags and a generator source identifier.

Structure tasks contain canonical expected outputs. Rejection tasks record the
expected error type and required error-message fragments.

## Commands

Generate the development split:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench generate
```

Run deterministic baselines:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench run
```

Run selected baselines:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench run `
  --baselines parent,oracle,invalid,molhands_direct
```

The runner writes `results.json` and `REPORT.md` under
`benchmarks/results/dev_baselines` by default.

## Baseline meaning

| Baseline | Purpose |
| --- | --- |
| `parent` | Negative control that returns the unchanged parent |
| `oracle` | Validates that each task accepts its recorded target |
| `shuffled` | Negative control that returns another task's target |
| `invalid` | Negative control that returns an unparsable structure |
| `molhands_direct` | Executes the recorded operation through MolHands |

The positive baselines validate task executability and oracle behavior. The
negative baselines verify that valid but unrelated structures are not accepted.
These are not LLM comparisons.

## Current validation result

The checked-in development run reports:

| Baseline | Semantic success |
| --- | ---: |
| `parent` | 0/58 |
| `oracle` | 58/58 |
| `shuffled` | 0/58 |
| `invalid` | 0/58 |
| `molhands_direct` | 58/58 |

See [the generated report](../results/dev_baselines/REPORT.md).
