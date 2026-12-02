# Development progress

Last updated: 2026-12-02

## Public release foundation

- The base package now depends only on RDKit and Pydantic.
- CReM is an optional `crem` extra and is imported only when a fragment
  operation needs it.
- MCP remains an optional `mcp` extra.
- MOLCANO is installed separately through an upstream checkout.
- The Windows bootstrap script defaults to the core plus MCP.
- Public scope and operation maturity are documented in
  [SCOPE.md](SCOPE.md).
- Private workspace paths have been removed from public-facing documentation.

## Operations

- Stable core: validation, candidate registration, atom mutation, bond-order
  mutation, substructure replacement, template listing, inspection, comparison,
  and atomic batch commits.
- Optional CReM backend: fragment mutation, growth, linking, and ring closure.
- Optional MOLCANO backend: decomposition, shared-atom-map fusion, edge-aware
  template fusion, and bounded fused-core search.
- Candidate records include canonical identity, parent lineage, backend,
  parameters, validation evidence, and operation provenance.
- Atom, bond, and fusion-edge IDs are derived from the stored canonical graph.

## Examples

Four end-to-end examples are available:

- atom editing with stable indices;
- multiple fragment candidates;
- edge-aware fused-ring construction;
- explicit rejection of an invalid operation.

Each example has a corresponding regression test and emits structured JSON.

## Benchmark development

The archived five-task pilot has been replaced by `benchmarks/molhands_bench`.

- schema: `molhands-edit-task.v1`;
- development split: 58 generated tasks;
- task families: atom edit, bond edit, substructure replacement, fused-ring
  construction, bounded fused-core search, and safe rejection;
- independent structure and rejection oracles;
- parent-copy and shuffled-target negative baselines;
- known-target and direct MolHands operation baselines.

The deterministic baseline run currently scores 0/58 for both negative
baselines and 58/58 for both positive baselines. These results validate the
development split and scoring flow; they are not a model comparison.

## Current limits

- The public package does not claim a fully general molecular editor.
- CReM operation output depends on the configured fragment database.
- CReM ring closure requires a v1 database.
- MOLCANO fused-ring operations remain experimental outside the tested
  template and junction cases.
- MOLCANO upstream license metadata needs review before redistribution or
  commercial use.
- The `chance` profile remains a compatibility profile rather than the default
  integration.

## Next

1. Add model-backed submission adapters for the new benchmark.
2. Expand the held-out test split after the development schema stabilizes.
3. Review and, where needed, extend the supported chemical boundary.
4. Complete cross-platform installation checks.
5. Revisit paper scope only after the expanded evaluation is available.
