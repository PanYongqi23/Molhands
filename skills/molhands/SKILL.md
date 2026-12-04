---
name: molhands
description: Use MolHands when an AI agent must propose, edit, connect, grow, or fuse molecular structures and needs verified candidate IDs instead of unconstrained SMILES. Use it for reusable molecular structure work; do not use it to claim experimental synthesis feasibility.
---

# MolHands

MolHands is the structure-operation layer. The agent proposes experiments and
selects operations; MolHands constructs and verifies molecular candidates.

## Hard rules

- Do not submit model-authored canonical SMILES as a formal proposal.
- Use `candidate_id` created by MolHands for every follow-up operation.
- For multistep work, feed each successful candidate ID into the next step and
  inspect again before selecting atom or bond indices.
- A candidate is only a draft until `molhands_commit_batch` succeeds.
- A candidate already used in a committed batch cannot consume another slot.
- Treat `register_reference` structures as research references, not new results.
- Use `decompose_structure` and `fuse_fragments` when the research idea requires
  a new fused-ring topology.
- For template-guided construction, use template and edge IDs returned by
  `molhands_list_fragment_templates`; do not invent edge IDs.
- Do not infer synthesis feasibility from structural validity.

## Workflow

1. Call `molhands_health`.
2. For a fused core, list templates and choose a seed and extension subset.
3. Register a known starting structure with `molhands_register_reference` or
   register a seed template with `molhands_register_template`.
4. Inspect it with `molhands_inspect_candidate`.
5. Choose an operation appropriate to the intended change.
6. Inspect and compare the returned candidate IDs.
7. Select distinct candidates and call `molhands_commit_batch` once.

## Operation selection

- End group, atom, or bond change: `molhands_replace_substructure`,
  `molhands_mutate_atom`, or `molhands_change_bond`.
- Tetrahedral chirality:
  - use `molhands_invert_atom_stereocenter` for an assigned R/S center;
  - use `molhands_set_atom_stereocenter` to request an exact R or S result;
  - use `molhands_clear_atom_stereocenter` to remove one assignment.
  - Take `atom_index` and `cip_code` from `molhands_inspect_candidate`.
- For `molhands_replace_substructure`, copy `old_smarts` exactly from the
  request. Put a complete connected replacement in `new_fragment_smiles`; for
  a neutral element use its ordinary unbracketed SMILES symbol (`N`, `O`, `F`,
  `Cl`). `[N]` is a radical, not neutral `N`. Use `replace_all=false` or omit
  it for one matching site, and `true` only for all matching sites.
- Fragment-level analog: `molhands_mutate_fragment`.
- Add a substituent: `molhands_grow_fragment`.
- Connect two fragments: `molhands_link_fragments`.
- Close a ring: `molhands_make_cycle`.
- New fused-ring topology:
  - One controlled edit: call `molhands_fuse_candidate_with_template` with a
    `candidate_edge_id` from `molhands_inspect_candidate.fusion_edges` and a
    `template_edge_id` from the template listing.
  - Bounded exploration: call `molhands_search_fused_cores` with a small
    template subset, ring bounds, and a result limit. Set `aromatic_only=true`
    only when the research question excludes quinoidal/non-aromatic cores.
  - Exact MOLCANO round-trip/debugging: call `molhands_decompose_structure`,
    then `molhands_fuse_fragments` with the returned tags.

For search limits, diversity guidance, and database modes, read
[references/fused-core-search.md](references/fused-core-search.md).

## Error handling

Read the tool error rather than editing a failed SMILES manually. For atom and
bond operations, take indices from `molhands_inspect_candidate`. If
`molhands_health` reports an optional backend unavailable, choose an operation
that uses an available backend or report the missing capability. The legacy
`chance` profile requires both MOLCANO and a configured CReM database.
