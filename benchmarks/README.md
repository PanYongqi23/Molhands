# Benchmarks

## Current development benchmark

Use `molhands_bench` for new work:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench run
```

It contains the versioned development task split, independent oracles,
deterministic positive and negative baselines, and generated reports under
`results/dev_baselines`.

The frozen real-molecule local-edit holdout is
`molhands_bench/data/test_tasks.jsonl`, with 28 tasks spanning non-fullerene
acceptors, TADF emitters, electrolytes, natural products, sugars, lipids, and
small peptides. It covers atom, bond, replacement, and rejection tasks, not
fused-ring construction. Its lock file records the file SHA-256 and must be
updated only when the split is intentionally replaced.

The separate frozen ring-fusion holdout is
`molhands_bench/data/test_ring_fusion_tasks.jsonl`. It contains 12 C-C, C-N,
and N-N fusion edits and runs the same five arms as the local-edit holdout.

The core multistep set is `molhands_bench/data/test_multistep_tasks.jsonl`. It
contains 15 two- and three-step edits, including R/S inversion, assignment, and
clearing. The deterministic direct baseline and negative controls are
replayable without an API key.

The tetrahedral stereochemistry holdout is
`molhands_bench/data/test_stereo_tasks.jsonl`, with 10 R/S editing tasks and
five rejection cases.

`molhands_bench/data/test_coverage_tasks.jsonl` combines local edits, ring
fusion, stereochemistry, and multistep trajectories into the 70-task all-feature
matrix used for cross-model comparisons.

`molhands_bench/data/test_application_tasks.jsonl` contains 12 application
tasks split evenly across materials fused-ring construction, paper/patent
structure audit, and chiral analog safety. It derives from audited task oracles
and supports the same paired model arms. See
[`docs/APPLICATION_SCENARIOS.md`](../docs/APPLICATION_SCENARIOS.md) for the
showcase and results.

The primary multi-model result is a three-model, three-seed comparison against
free-form SMILES, generic RDKit MCP tools, and RDKit code generation. See
`results/model_suites/final_holdout_multiseed_20261202/SUMMARY.md`.
GPT has a separate environment-resolved profile in
`gpt_model_profiles.json`.

See [molhands_bench/README.md](molhands_bench/README.md).

## Archived pilot

`legacy/agent_hallucination.py` and
`results/agent_hallucination_20261125` are retained as the original five-task
pilot. They motivated the new benchmark but are not its task schema or release
gate.
