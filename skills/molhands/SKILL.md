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
- A candidate is only a draft until `molhands_commit_batch` succeeds.
- A candidate already used in a committed batch cannot consume another slot.
- Treat `register_reference` structures as research references, not new results.
- Use `decompose_structure` and `fuse_fragments` when the research idea requires
  a new fused-ring topology.
- Do not infer synthesis feasibility from structural validity.

## Workflow

1. Call `molhands_health`.
2. Register a known starting structure with `molhands_register_reference`.
3. Inspect it with `molhands_inspect_candidate`.
4. Choose an operation appropriate to the intended change.
5. Inspect and compare the returned candidate IDs.
6. Select distinct candidates and call `molhands_commit_batch` once.

## Operation selection

- End group, atom, or bond change: `molhands_replace_substructure`,
  `molhands_mutate_atom`, or `molhands_change_bond`.
- Fragment-level analog: `molhands_mutate_fragment`.
- Add a substituent: `molhands_grow_fragment`.
- Connect two fragments: `molhands_link_fragments`.
- Close a ring: `molhands_make_cycle`.
- New fused-ring topology:
  1. call `molhands_decompose_structure`;
  2. choose fragments with compatible shared atom-map tags;
  3. call `molhands_fuse_fragments`;
  4. inspect the returned candidate.

## Error handling

Read the tool error rather than editing a failed SMILES manually. For atom and
bond operations, take indices from `molhands_inspect_candidate`. If MOLCANO is
unavailable in the CHANCE profile, stop: that profile is not valid without the
fused-ring backend.
