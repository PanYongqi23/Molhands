# Development log

## 2026-11-25

### Project initialized

- Created the standalone `D:\projects\molhands` repository.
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
