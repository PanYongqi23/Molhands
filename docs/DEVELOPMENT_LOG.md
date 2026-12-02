# Development log

## 2026-11-25

### Project initialized

- Created the standalone MolHands repository.
- Chose the name MolHands and the positioning:
  "Molecular structure operations for AI agents."
- Fixed the architecture boundary: Python core library, MCP as the main Agent
  interface, Skill as companion usage guidance, and CLI as a minimal diagnostic
  surface.

### Backend investigation

- Reviewed the operation spaces used by MolAct, MolHop, AgentDrug, MECo,
  MolLingo, CReM, and MOLCANO.
- Selected CReM for mature fragment operations.
- Selected MOLCANO as a mandatory backend for the CHANCE profile because its
  shared-atom junction model can represent fused rings, not only bond linking.
- Confirmed `chemicalgof` is MIT licensed and can be installed directly.

### Implementation

- Added RDKit chemistry validation and graph operations.
- Added CReM fragment operation adapter.
- Added MOLCANO decomposition and fusion adapter.
- Added SQLite candidate and batch storage.
- Added MCP tool surface.
- Added Agent Skill.

### Environment findings

- CReM requires RDKit 2025.3.5 or newer.
- MOLCANO's bundled `chemicalgof` package pins RDKit 2023.9.5, while MOLCANO's
  README documents relaxing that constraint. MolHands installs the package
  without dependencies and retains RDKit 2025.9.1.
- MOLCANO's `pyproject-deps.txt` unnecessarily contains its full training stack.
  MolHands installs only the converter dependencies.
- MCP SDK 2.x renamed `FastMCP` to `MCPServer`; MolHands uses the v2 interface.

### Validation

- End-to-end smoke test: registered naphthalene, decomposed it into two
  MOLCANO fragments sharing a bonded atom pair, and verified that re-assembly is
  rejected as a duplicate rather than becoming a new candidate.
- CReM smoke test generated a fragment mutation from the bundled small library.
- MCP tool discovery returned all 16 `molhands_*` tools; a direct MCP
  `molhands_health` call returned the expected structured payload.
- A real MCP `Client` started `molhands.mcp_server` as a stdio subprocess,
  listed tools, and received structured health output.
- A genuine new fused-ring test assembled three map-tagged benzene fragments
  into phenanthrene (C14H10, three aromatic rings) and committed it.
- The companion Skill passed `skill-creator` validation.

### Reliability hardening

- Added stable atom and bond indices to candidate inspection so Agent-directed
  local edits do not depend on guessed numbering.
- Added fragment validation before MOLCANO assembly: connected components,
  non-empty positive atom-map tags, unique tags within a fragment, and a
  connected junction graph across fragments.
- Added transactional cross-batch duplicate rejection. A candidate can consume
  one committed proposal slot only.
- Fixed the batch listing query to sort by the stored `created_at` column.
- Full local test result: `15 passed`.

### Generic fragment data and combinatorial fused cores

- Added a versioned 36-template aromatic library covering common carbocycles,
  nitrogen/oxygen/sulfur/selenium heterocycles, and fused-ring seeds.
- Derived fusion-edge IDs from validated molecular graphs. Templates without a
  valid outer C-C fusion edge remain usable as seeds but expose no fake edge.
- Added controlled edge-to-MOLCANO translation, one-step candidate/template
  fusion, and a bounded symmetry-aware fused-core search.
- Added workspace-level database configuration for general and CHANCE profiles.
- Validated a local ChEMBL33 CReM database and configured it for development.
- Verified the 13.5 GB v0 database with a real CReM mutation.
- Added the official 159 MB `chembl22_sa2_hac12.db.gz` downloader with pinned
  size, MD5, extraction, SQLite validation, and SHA-256 metadata.
- Added explicit handling for CReM v0 databases without named fragment sets.
- CReM v0 ring closure now fails with a clear message directing fused-ring work
  to MOLCANO.
- Search examples generate quinoline, naphthalene, benzothiophene, and related
  two-ring cores from a small template subset.
- Added MCP error translation so expected domain failures remain actionable
  instead of becoming generic server crashes.
- Full local test result: `24 passed`.

### C-N, bridgehead, and non-peripheral fusion correction

- Replaced the outer C-C/H-only fusion-site filter with graph-derived aromatic
  C-C, C-N, and N-N sites.
- Added bond-ring membership and anchor-hydrogen metadata to every fusion site.
- Added both orientations for asymmetric C-N junction maps.
- Detected MOLCANO's silent partial-merge failure by checking that output atom
  count equals the full fragment-union atom count.
- Added rejection of radicals and enabled neutral sp2/quinoidal fused products.
- Added an optional strict `aromatic_only` search switch.
- Verified pyridine + pyrrole C-N fusion to an indolizine-type structure.
- Verified neutral all-ring sp2 products from non-peripheral/bridgehead sites.
- Full local test result: `25 passed`.

### Agent hallucination pilot

- Added a reproducible paired benchmark across DeepSeek-V4.1-Flash and
  Qwen3.8-Flash.
- Compared free-form final SMILES, generic structural checks, and mandatory
  MolHands structural actions on five editing tasks.
- Free-form and generic checks each achieved 6/10 semantic successes; MolHands
  achieved 10/10.
- All easy atom/substituent tasks succeeded in every arm. The separation came
  from C-N fused and non-peripheral quinoidal products.
- Recorded the pilot and its limitations in
  `docs/archive/AGENT_HALLUCINATION_PILOT.md`.
- The regression suite passed in the development environment at that
  checkpoint.

### T0 integration hardening

- Fixed SQLite connection lifetime in candidate storage; transactions now commit
  or roll back and always close before temporary workspaces are removed.
- Verified MolHands operations can back a per-researcher T0 workspace in CHANCE.
- Version: `0.2.3`.

## 2026-12-02

### Public preview and model-backed benchmark

- Separated the stable RDKit core from optional CReM, MOLCANO, and MCP
  dependencies.
- Published the current public operation boundary, installation paths,
  four executable examples, and third-party licence notes.
- Replaced the five-task pilot with the 58-task
  `molhands-edit-task.v1` development split.
- Added deterministic positive and negative baselines and a versioned result
  report.
- Added OpenAI-compatible model submission adapters for `freeform`, `checked`,
  and mandatory structured-operation arms.
- Added oracle isolation tests, call telemetry, semantic/tool recovery traces,
  model runs, and API-free replay.
- Prompt v1.2 with `gpt-5.6-luna` scored 40/58, 41/58, and 58/58 for the three
  arms on the development split.
- The v1.1 diagnostic run scored 56/58 for MolHands. Its two failures came from
  an invalid model-supplied optional argument; v1.2 correctly relies on backend
  defaults and resolves both cases.
- Full local regression result: `42 passed`; `ruff` reports no issues.
- Published the source and generated evaluation artifacts to the private
  `PanYongqi23/Molhands` repository. The model-evaluation feature checkpoint is
  commit `56e671f`; subsequent documentation updates may advance `main`.
- Added [PROGRESS.md](PROGRESS.md) as the canonical handoff page, with current
  state, test evidence, model results, known limits, verification commands, and
  next priorities.
