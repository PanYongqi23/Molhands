# Real-molecule local-edit holdout report

Date: 2026-12-02

This report covers local atom, bond, substitution, and rejection edits only.
Ring fusion, stereochemistry, and multistep results are not part of its 28-task
score. See [COVERAGE_MATRIX.md](COVERAGE_MATRIX.md) for the complete comparison.

## Protocol

This is the primary MolHands model result for the current development cycle.
The final held-out split is separate from the earlier calibration split used to
debug task generation and rejection scoring.

- Frozen file: `benchmarks/molhands_bench/data/test_tasks.jsonl`
- File SHA-256: `82bb8fb7504b25b6f9822270eec073f7c344c04fae3694673ad6e7f8d166373c`
- Canonical task-set SHA-256:
  `07c63b56b36136289e21a8d8b61e69f76455199f695915a70a3d203ccf4d7cc8`
- Tasks: 28
- Domains: seven, with four tasks per domain
- Models: DeepSeek-V4.1-Flash, Qwen3.8-Flash, GLM-4-FlashX
- Seeds: 0, 1, 2
- Arms: freeform, checked, RDKit code, generic RDKit MCP tools, MolHands
- Temperature: 0.0
- Semantic corrections: at most two
- Total task-arm evaluations: 1,260

The split contains 28 tasks built from 14 real PubChem structures across
non-fullerene acceptors, TADF emitters, electrolyte solvents, natural products,
sugars, lipids, and small peptides. It contains seven atom edits, seven bond
edits, seven substructure replacements, and seven safe-rejection tasks. It does
not contain fused-ring construction or bounded fused-core search; those are
evaluated in the separate [ring-fusion holdout](RING_FUSION_REPORT.md).

| Domain | Molecules |
| --- | --- |
| Non-fullerene acceptors | IEICO-4F, IT-4F |
| TADF emitters | 4CzPN, CzDBA |
| Electrolytes | diethyl carbonate, tetrahydrofuran |
| Natural products | paclitaxel, berberine |
| Sugars | trehalose, maltose |
| Lipids | linoleic acid, DOPC |
| Small peptides | leupeptin, bacitracin |

The oracle and direct-operation baselines score `28/28`. Parent-copy, shuffled
target, and invalid-structure baselines score `0/28`.

## Primary result

Each cell pools three seeds, so an arm contains 84 task evaluations per model.

| Model | Arm | Success | Rate | Seed stdev | Valid-but-wrong | Invalid |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| DeepSeek | freeform | 32/84 | 38.1% | 2.1% | 17 | 24 |
| DeepSeek | checked | 32/84 | 38.1% | 4.1% | 13 | 27 |
| DeepSeek | RDKit code | 58/84 | 69.0% | 5.5% | 5 | 9 |
| DeepSeek | RDKit MCP | 81/84 | 96.4% | 0.0% | 3 | 0 |
| DeepSeek | MolHands | 81/84 | 96.4% | 0.0% | 3 | 0 |
| Qwen | freeform | 47/84 | 56.0% | 2.1% | 7 | 11 |
| Qwen | checked | 52/84 | 61.9% | 4.1% | 6 | 7 |
| Qwen | RDKit code | 55/84 | 65.5% | 2.1% | 7 | 1 |
| Qwen | RDKit MCP | 84/84 | 100.0% | 0.0% | 0 | 0 |
| Qwen | MolHands | 79/84 | 94.0% | 5.5% | 0 | 5 |
| GLM | freeform | 3/84 | 3.6% | 0.0% | 56 | 4 |
| GLM | checked | 3/84 | 3.6% | 0.0% | 30 | 30 |
| GLM | RDKit code | 6/84 | 7.1% | 0.0% | 0 | 47 |
| GLM | RDKit MCP | 69/84 | 82.1% | 0.0% | 9 | 6 |
| GLM | MolHands | 78/84 | 92.9% | 0.0% | 6 | 0 |

MolHands improves over free-form SMILES by 58.3 points for DeepSeek, 38.1
points for Qwen, and 89.3 points for GLM. It improves over RDKit code by 27.4,
28.6, and 85.7 points respectively.

The comparison with a stateful generic RDKit MCP surface is not consistently
favourable: DeepSeek ties at 96.4%, Qwen's RDKit MCP arm scores 100% versus
94.0% for MolHands, and GLM's MolHands arm scores 92.9% versus 82.1% for RDKit
MCP. The current holdout therefore does not establish that candidate IDs,
provenance, and batch semantics improve raw edit fidelity over a competent
generic chemistry tool surface.

This comparison is deliberately narrow. In this local-edit run, the
`rdkit_mcp` arm was a stateful control exposing atom mutation, bond mutation,
and substructure replacement. It deliberately calls the same RDKit helpers as
MolHands so the comparison isolates the interface contract rather than two
chemistry implementations. The current control also accepts a model-authored
complete SMILES through `rdkit_apply_smiles`; that path is used by the separate
ring-fusion experiment. MolHands exposes the local edits plus candidate
lineage, provenance, atomic batches, templates, and fused-ring operations. A
local-edit split is therefore a test where the two surfaces should overlap; it
is not an overall capability comparison.

## Interpretation

The strong result is that removing final free-form structure generation is
valuable. Ordinary validity checks do not close the semantic gap, and code
generation is better than free-form SMILES but still substantially weaker than
typed chemistry operations.

The unresolved result is the narrow gap between MolHands and generic RDKit MCP
tools. On this local-edit split, both usually can perform the edit. The Qwen
operation-argument diagnostic was completed in
[INTERFACE_CALIBRATION.md](INTERFACE_CALIBRATION.md): prompt v1.4 fixed the
bracketed-radical failure mode and the independent calibration run scored
28/28.

The split tests instruction-to-structure fidelity on local edits. It does not
measure fused-ring construction, synthesis feasibility, molecular properties,
CReM dependency behaviour, multi-step planning, or creative molecular design.
Ring fusion is measured separately in
[RING_FUSION_REPORT.md](RING_FUSION_REPORT.md).

## GPT supplementary result

`gpt-5.6-luna` was run on the same 28-task holdout for seed 0 with all five
arms:

| Arm | Semantic success | Rate | Invalid | Rejection mismatch |
| --- | ---: | ---: | ---: | ---: |
| freeform | 24/28 | 85.7% | 2 | 2 |
| checked | 25/28 | 89.3% | 2 | 1 |
| RDKit code | 22/28 | 78.6% | 1 | 5 |
| generic RDKit MCP | 28/28 | 100.0% | 0 | 0 |
| MolHands | 28/28 | 100.0% | 0 | 0 |

This is a single-seed supplementary population because GPT uses a separate
provider profile. It again shows no advantage over generic RDKit MCP on local
edits. See [the GPT holdout report](GPT_HOLDOUT_REPORT.md).

## Cost and telemetry

The suite recorded 3.42 million tokens and an estimated API cost of
approximately ¥2.44 using the provider prices captured in the model profile.
Raw requests, responses, tool traces, candidate structures, token usage, and
replayable submissions are under
`benchmarks/results/model_suites/final_holdout_multiseed_20261202`.
