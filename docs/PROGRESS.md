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
- Versioned library of 36 aromatic rings, heterocycles, and fused-ring seeds.
- Graph-derived fusion-edge IDs and controlled template-to-MOLCANO translation.
- Explicit candidate-with-template fusion and bounded combinatorial core search.
- Local workspace database configuration for general and CHANCE profiles.
- Standard CReM database downloader with pinned size, MD5, SQLite validation,
  and installation metadata.
- CReM v0/v1 adaptation and explicit v0 ring-closure limitation.

## Validation status

- `28 passed` in the local Windows environment.
- CHANCE profile reports ready with MOLCANO `1.0.1.dev1+gfb606b549`.
- CHANCE uses the existing local CReM v0 database
  `chembl33_sa25_f5.db` (13.5 GB uncompressed).
- The large ChEMBL database generated a real CReM fragment mutation.
- Template search produced distinct aromatic two-ring cores from benzene,
  pyridine, and thiophene.
- C-N fusion produced an indolizine-type structure from pyridine and pyrrole.
- Non-peripheral/bridgehead sites are exposed and can produce valid neutral,
  all-ring sp2 quinoidal bicyclic products.
- MOLCANO output must contain every input fragment atom; silent partial merges
  are rejected.
- Three map-tagged benzene fragments assemble into phenanthrene:
  `c1ccc2c(c1)ccc1ccccc12`, C14H10, three aromatic rings.
- Naphthalene decomposition round-trips to the same reference and is rejected as
  a new candidate.
- CReM generates a fragment mutation from the bundled smoke-test library.
- MCP exposes 20 `molhands_*` tools and returns structured health output through
  both an in-process check and a real stdio client round trip.
- MCP domain errors preserve their error type and actionable message for Agents.
- A paired real-agent pilot measured 60% semantic success for free-form SMILES,
  60% after generic structural checks, and 100% with MolHands construction
  across 10 paired evaluations per arm.
- v0.2.3 closes SQLite connections explicitly so per-run and per-researcher
  workspaces can be removed or reopened reliably on Windows.
- The companion Skill passes the `skill-creator` validator.

## Current limitations

- MOLCANO's trained de novo checkpoint is not bundled. The deterministic
  fragment decomposition and assembly path is available.
- MOLCANO upstream has inconsistent license metadata between `pyproject.toml`
  and `LICENSE.md`; CHANCE is a research project. Any broader redistribution
  needs a separate license review.
- MCP v2.3 is used; older FastMCP client examples are not compatible.
- CReM v0 databases do not support `make_cycle`; CHANCE uses MOLCANO for fused
  ring construction.
- Search currently requires every heavy atom to remain inside the fused ring
  system and ring atoms to be sp2. Non-ring linker combinations use CReM's
  `link_fragments` operation.

## Next

1. Integrate MolHands with the CHANCE researcher harness.
2. Add optional access to a trained MOLCANO generation checkpoint.
3. Benchmark fused-core search latency and diversity on the standard and large
   ChEMBL databases.
4. Add carbon-nitrogen/charged fusion rules only after dedicated valence tests.
5. Integrate core-level property scoring with the CHANCE evaluation pipeline.
