# Frozen ring-fusion holdout

Date: 2026-12-02

## Protocol

Ring fusion is evaluated as a separate frozen task file so the existing
local-edit holdout remains comparable:

- Frozen file: `benchmarks/molhands_bench/data/test_ring_fusion_tasks.jsonl`
- File SHA-256:
  `85c51c4feacc1b3503d346a88183e44aeb602a5092c479249fb5caedb9c0c6df`
- Canonical task-set SHA-256:
  `75643d7bcb97c2b91fecf48cbd4f39b9c7b23a84a1e4545a989dd67975af51c9`
- Tasks: 12
- Models: DeepSeek-V4.1-Flash, Qwen3.8-Flash, GLM-4-FlashX
- Seeds: 0, 1, 2
- Temperature: 0.0
- Arms: freeform, checked, RDKit code, generic RDKit MCP, MolHands

The operation is `fuse_candidate_with_template`. The Agent must choose the
exact candidate edge and template edge supplied in the instruction. Every
target is verified as a single connected structure with a higher ring count
than its parent. The task set includes:

| Fusion edge | Tasks |
| --- | ---: |
| C-C | 7 |
| C-N | 3 |
| N-N | 2 |

The templates cover benzene, furan, imidazole, pyrazole, pyridazine, pyridine,
pyrrole, thiophene, and 1,2,4-triazine extending both single-ring parents and
fused seeds such as quinoline, carbazole, anthracene, and phenanthrene.

## Comparable generic MCP

The generic `rdkit_mcp` control now exposes `rdkit_apply_smiles`. This lets the
model author a complete SMILES and submit it through an MCP validation call.
Generic MCP is therefore capability-comparable on ring fusion even though it
does not expose a dedicated fusion operation. Its failures are actual wrong
structures or invalid SMILES, not missing fusion tools.

`rdkit_code` is retained as an additional general-purpose baseline because the
model can implement fusion with RDKit graph operations.

## Results

Each model/arm cell pools three seeds, so each cell contains 36 evaluations.

| Model | Arm | Success | Rate | Valid but wrong | Invalid |
| --- | --- | ---: | ---: | ---: | ---: |
| DeepSeek | freeform | 0/36 | 0.0% | 1 | 35 |
| DeepSeek | checked | 0/36 | 0.0% | 0 | 36 |
| DeepSeek | RDKit code | 8/36 | 22.2% | 19 | 9 |
| DeepSeek | generic MCP | 0/36 | 0.0% | 34 | 2 |
| DeepSeek | MolHands | 36/36 | 100.0% | 0 | 0 |
| Qwen | freeform | 0/36 | 0.0% | 16 | 20 |
| Qwen | checked | 0/36 | 0.0% | 3 | 33 |
| Qwen | RDKit code | 1/36 | 2.8% | 5 | 2 |
| Qwen | generic MCP | 0/36 | 0.0% | 28 | 7 |
| Qwen | MolHands | 36/36 | 100.0% | 0 | 0 |
| GLM | freeform | 0/36 | 0.0% | 22 | 12 |
| GLM | checked | 0/36 | 0.0% | 11 | 24 |
| GLM | RDKit code | 0/36 | 0.0% | 1 | 32 |
| GLM | generic MCP | 0/36 | 0.0% | 36 | 0 |
| GLM | MolHands | 36/36 | 100.0% | 0 | 0 |

MolHands completed all 108 fused-ring evaluations without a semantic
correction. The strongest non-MolHands arm was DeepSeek RDKit code at 8/36.

The suite used about 1.59 million tokens and cost approximately ¥1.28 at the
provider prices captured in the model profiles.

GPT was added in the unified all-feature rerun:

| Model | Freeform | Checked | RDKit code | Generic MCP | MolHands |
| --- | ---: | ---: | ---: | ---: | ---: |
| GPT-5.5 | 6/12 | 6/12 | 8/12 | 0/12 | 12/12 |
| GPT-5.6-Luna | 3/12 | 4/12 | 4/12 | 6/12 | 12/12 |

The local-edit tie between MolHands and generic MCP therefore does not hold for
ring fusion. See [COVERAGE_MATRIX.md](COVERAGE_MATRIX.md).

## Interpretation

This result directly tests MolHands' intended fused-ring value and removes the
main ambiguity in the earlier local-edit holdout. It supports a strong
ring-fusion claim for these 12 frozen tasks on the three evaluated models. It
does not establish success for all chemistry, arbitrary bridgehead fusions, or
creative synthesis targets.

Artifacts:

- `benchmarks/results/model_suites/ring_fusion_holdout_20261202`
