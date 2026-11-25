# Development progress

Last updated: 2026-11-25

## Implemented

- Project identity and positioning as an Agent-first molecular operation layer.
- Python package and installable `molhands` core.
- RDKit validation, canonicalization, descriptors, graph diff, atom mutation,
  bond-order mutation, and substructure replacement.
- CReM adapter for fragment mutation, growth, linking, and ring closure.
- MOLCANO adapter for decomposition and shared-atom fused-ring assembly.
- SQLite candidate registry with ID, hash, parent lineage, backend, parameters,
  provenance, and validation state.
- Atomic batch commit with duplicate, reference-only, and cross-batch reuse
  rejection.
- Stable atom and bond index inventories for Agent-directed edits.
- MCP server exposing the full Agent operation surface.
- Minimal CLI for health checks and administrative debugging.
- Companion Agent Skill.
- Initial unit and integration tests.

## Validation status

- `15 passed` in the local Windows environment.
- CHANCE profile reports ready with MOLCANO `1.0.1.dev1+gfb606b549`.
- Three map-tagged benzene fragments assemble into phenanthrene:
  `c1ccc2c(c1)ccc1ccccc12`, C14H10, three aromatic rings.
- Naphthalene decomposition round-trips to the same reference and is rejected as
  a new candidate.
- CReM generates a fragment mutation from the bundled smoke-test library.
- MCP exposes 16 `molhands_*` tools and returns structured health output through
  both an in-process check and a real stdio client round trip.
- The companion Skill passes the `skill-creator` validator.

## Current limitations

- The generic CReM database bundled for smoke tests is deliberately small. Real
  research should point `MOLHANDS_CREM_DB` at a project-specific fragment
  database.
- MOLCANO's trained de novo checkpoint is not bundled. The deterministic
  fragment decomposition and assembly path is available.
- MOLCANO upstream has inconsistent license metadata between `pyproject.toml`
  and `LICENSE.md`; CHANCE is a research project. Any broader redistribution
  needs a separate license review.
- MCP v2.3 is used; older FastMCP client examples are not compatible.
- MOLCANO fusion accepts fragment-level junction notation. A future fragment
  registry should make junction relabeling and cross-structure combination more
  constrained for Agents.

## Next

1. Integrate MolHands with the CHANCE researcher harness.
2. Replace the small CReM smoke library with a curated non-fullerene acceptor
   fragment database.
3. Add optional access to a trained MOLCANO generation checkpoint.
4. Benchmark fragment/fusion operation latency and result diversity.
5. Add a controlled fragment registry and junction-relabel operation.
