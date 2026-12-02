# Benchmarks

## Current development benchmark

Use `molhands_bench` for new work:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench run
```

It contains the versioned development task split, independent oracles,
deterministic positive and negative baselines, and generated reports under
`results/dev_baselines`.

See [molhands_bench/README.md](molhands_bench/README.md).

## Archived pilot

`legacy/agent_hallucination.py` and
`results/agent_hallucination_20261125` are retained as the original five-task
pilot. They motivated the new benchmark but are not its task schema or release
gate.
