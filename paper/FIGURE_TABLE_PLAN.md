# MolHands short-paper figure and table plan

All scientific figures are generated from frozen task or result data. The
generated release-cover artwork is not a scientific figure.

| Item | Role in manuscript | Source | Status |
| --- | --- | --- | --- |
| Figure 1 | Model × task-family MolHands matrix | `reports/release_assets/fig2_model_matrix.png`; all five seed-0 coverage runs | Ready |
| Figure 2 | Paired application-scenario comparison | `reports/release_assets/fig4_application_scenarios.png`; application report JSON | Ready |
| Figure 3 | Structure-level failure cases | `reports/release_assets/fig3_case_studies.png`; frozen oracles and recorded outputs | Ready |
| Interface schematic | Optional Figure 1(a) or supplementary | `reports/release_assets/fig1_interface.png` | Ready; current manuscript cites it in the release report, not the main result section |

| Table | Role | Source | Status |
| --- | --- | --- | --- |
| Table 1 | Five submission arms and participant constraints | `docs/EVALUATION.md`; evaluator code | Ready |
| Table 2 | Unified matrix totals | frozen coverage results | Ready |
| Extended table | Task-family and seed protocol | `docs/COVERAGE_MATRIX.md`, split lock files | Ready for supplement |

## Remaining figure work before submission

1. Decide venue column width and convert current Matplotlib figures to the
   venue's required final-size dimensions.
2. Replace generic model display labels only if a venue requires anonymized
   provider names; do not alter numeric data.
3. Generate a supplementary task-flow figure for multi-step candidate lineage
   if the full task appendix is not accepted.
4. Check print conversion of the teal sequential scale. The current matrix
   also carries exact `success/total` labels, so colour is not the sole encoding.

## Deliberate omissions

The manuscript should not include the Qwen-generated cover as evidence. It also
should not imply that application or fused-ring performance predicts molecular
property, synthesizability, or experimental utility.
