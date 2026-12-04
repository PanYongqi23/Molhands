# MolHands experiment report

- `MolHands_v0.3.0a1_release_report.docx`: illustrated public-facing developer
  preview report.
- `MolHands_v0.3.0a1_release_report.pdf`: PDF rendering of the release report.
- `MolHands_v0.3.0a1_release_report.html`: self-contained web version with the
  cover and figures embedded.
- `MolHands_v0.3.0a1_release_report.md`: editable Markdown narrative.
- `release_report.css`: print/screen typography for the standalone web report.
- `release_assets/`: four release figures generated from frozen result JSON.
- `MolHands实验报告_20261203.docx`: Chinese Word report with embedded 2D
  skeletal structures.
- `MolHands实验报告_20261203.md`: Markdown version with the same narrative and
  relative image links.
- `agent_edit_report_20261203_assets/`: RDKit-generated PNG structural figures.

The report now also includes a P0–P2 application supplement with the 12-task
three-arm comparison, a fused-ring candidate gallery, and the explicit boundary
between structure construction and downstream property/synthesis claims.

## Regenerate the release report

Install the report-only dependencies and run both generators:

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[report]"
.\.venv\Scripts\python.exe scripts\generate_release_figures.py
.\.venv\Scripts\python.exe scripts\build_release_report.py
.\.venv\Scripts\python.exe scripts\build_short_paper.py
```

The release report uses the checked-in frozen task files and model-result JSON.
The Qwen-generated cover is editorial artwork and is never used as a data
figure. When Pandoc is available, the builder also emits the self-contained
HTML report. The PDF is exported from the generated Word document on the
release workstation.

## Regenerate the archived internal report

Regenerate both report formats from the checked-in benchmark outputs:

```powershell
.\.venv\Scripts\python.exe -m pip install python-docx
.\.venv\Scripts\python.exe scripts\build_agent_edit_report.py
```

The report reads the frozen coverage task set and the five model result files
under `benchmarks/results/model_suites/all_features_all_models_20261203`, plus
the application summary under
`benchmarks/results/application_comparison_20261203`.
