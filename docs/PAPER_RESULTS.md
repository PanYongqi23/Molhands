# From Valid to Exact

## Reproduce the results

Install MolHands from the repository root in a Python 3.11 or 3.12 environment.
Run the verification module from that directory. It reads the saved responses
and re-executes the MolHands actions locally. It uses no model API or key.

```sh
python -m pip install -e .
python -m scripts.verify_paper_results
```

The check counts exact outcomes in three suites, verifies the OPV-DB task
and catalog locks, and replays 630 MolHands runs with 976 tool traces.
Use a Git checkout to preserve the line endings used for the file hashes.

## Evidence by experiment

| Question | Tasks | Frozen outputs |
| --- | --- | --- |
| Which edits succeeded? | [70 primary tasks](../benchmarks/molhands_bench/data/test_coverage_tasks.jsonl) | [Three models, three seeds and seven interfaces](../benchmarks/results/model_suites/paper_ablation_20261215_semantic_rejection/SUMMARY.md) |
| How does the interface handle new ring systems? | [18 fusion tasks](../benchmarks/molhands_bench/data/test_fusion_generalization_tasks.jsonl) | [162 MolHands evaluations](../benchmarks/results/model_suites/fusion_generalization_20261217/SUMMARY.md) |
| How does performance vary with size? | [48 local tasks](../benchmarks/molhands_bench/data/test_size_balanced_v2_tasks.jsonl) | [Size comparison](../benchmarks/results/model_suites/size_balanced_v2_20261218/SUMMARY.md) |
| How do errors accumulate? | [24 construction tasks](../benchmarks/molhands_bench/data/test_mixed_trajectory_tasks.jsonl) | [Chains of two to eight operations](../benchmarks/results/model_suites/mixed_trajectory_20261217/SUMMARY.md) |
| Does label format matter? | [90 matched tasks](../benchmarks/molhands_bench/data/test_capability_matched_tasks.jsonl) | [Short labels and persistent IDs](../benchmarks/results/model_suites/capability_matched_20261218/SUMMARY.md) |
| Does the edited structure retrieve the intended record? | [40 acceptors](../benchmarks/molhands_bench/data/test_public_downstream_tasks.jsonl) | [OPV-DB analysis](../benchmarks/results/model_suites/public_downstream_20261218/DOWNSTREAM_ANALYSIS.md) |

Each [suite](../benchmarks/results/model_suites) stores the task identifiers,
prompts, model responses and evaluated submissions in its run directories.
See the [robustness analysis](ROBUSTNESS_AND_FAILURE_EVIDENCE.md) for
paraphrases and atom-index aliases. The benchmark supplies the requested
operations and their order. Planning a route to a target remains open.

## Reading Figure 4

The [figure data](../reports/release_assets/paper_fig6_applications.json)
contain the structures and counts. Panel a illustrates the lookup with a
separate molecule (maximum reported efficiency 1.24%). Panel b counts 120
queries per interface. Panel c follows a benchmark target with a maximum
reported efficiency of 10.4%. This experiment measures retrieval, not
photovoltaic performance prediction.

The [acceptor catalog](../benchmarks/molhands_bench/data/public_opvdb_v2_0_0_catalog.json)
is derived from J. Qiu and X. Yang, [OPV-DB v2.0.0](https://doi.org/10.5281/zenodo.23951239),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We canonicalized
acceptors from binary-device rows and retained their maximum reported
power-conversion efficiencies, source DOIs and row identifiers.
