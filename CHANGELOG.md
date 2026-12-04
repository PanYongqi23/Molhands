# Changelog

All notable public changes are documented here. MolHands follows PEP 440
versioning. The current 0.x releases are developer previews and may change
their experimental interfaces between minor versions.

## [0.3.0a1] - 2026-12-04

First public developer-preview candidate.

### Added

- Typed tetrahedral R/S assignment, inversion, and clearing.
- Stable candidate lineage for two- and three-step molecular editing.
- Template-edge ring fusion for C-C, C-N, and N-N edges.
- Bounded aromatic fused-core search.
- OpenAI-compatible Chat Completions and Responses protocol adapters.
- Five paired evaluation arms: free-form SMILES, checked SMILES, model-authored
  RDKit code, generic RDKit MCP, and typed MolHands operations.
- Frozen 28-task real-molecule local-edit holdout, 12-task ring-fusion holdout,
  15-task stereochemistry holdout, 15-task multistep set, and 70-task coverage
  matrix.
- Separate 12-task application suite for materials fusion, literature audit,
  and chiral analogs.
- Offline replay of saved model submissions.
- Reproducible release figures, illustrated Word/PDF/Markdown report, and
  short-paper draft.
- Local Qwen-Image concept-art manifest and prompt provenance.

### Changed

- Public scope now distinguishes the stable RDKit core from optional CReM,
  MOLCANO, and MCP adapters.
- Generic RDKit MCP control can submit a complete model-authored SMILES.
- Project classifiers describe tested Windows and Linux support rather than an
  untested operating-system-independent claim.
- Installation and release metadata include a dedicated `report` extra.

### Known limitations

- Local atom, bond, and replacement editing substantially overlaps with a
  competent generic RDKit MCP surface.
- Multistep success remains limited by model planning and recovery.
- CReM operations are not yet represented in the final frozen matrix.
- Ring-fusion evidence does not cover every bridgehead topology.
- Double-bond E/Z, axial, and helical stereochemistry remain out of scope.
- MOLCANO is installed from upstream and its license metadata must be reviewed
  before redistribution or commercial use.

[0.3.0a1]: https://github.com/PanYongqi23/Molhands/releases/tag/v0.3.0a1
