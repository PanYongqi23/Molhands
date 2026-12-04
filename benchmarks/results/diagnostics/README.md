# Diagnostic runs

These artifacts are retained for debugging only and are not primary evidence.

- `gpt_calibration_multiseed_20261202` contains the interrupted GPT run over
  the earlier calibration split. It was stopped after a provider `502` burst
  showed that multi-seed execution had started before single-seed audit.
- `interface_calibration_baselines_20261202` reruns the deterministic
  calibration controls after the replacement-contract change.
- `interface_calibration_qwen_v1.4_20261202` is the post-fix Qwen run on the
  independent calibration split. It scored 28/28.
- `interface_calibration_gpt-5_6-luna_20261202` is a one-seed remote check of
  the v1.4 MolHands arm on the independent calibration split. It scored 28/28.
- GPT holdout smoke runs remain under `../model_runs/`.

Primary results use the frozen real-molecule holdout and non-GPT models:
`../model_suites/final_holdout_multiseed_20261202/SUMMARY.md`.
