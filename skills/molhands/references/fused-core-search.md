# Fused-core search

Read this when the task requires a new fused-ring skeleton rather than a local
substituent edit.

## Choose the mode

- Use `molhands_fuse_candidate_with_template` for one deliberate fusion. Select
  `candidate_edge_id` and `template_edge_id` from listed tool data.
- Use `molhands_search_fused_cores` when the Agent wants the backend to explore
  several edge arrangements among a chosen template alphabet.
- Use `molhands_fuse_fragments` only for exact MOLCANO fragment-level debugging
  or when fragments already came from `molhands_decompose_structure`.

## Search guidance

Start narrow. A useful first pass is:

```json
{
  "seed_template_id": "benzene",
  "template_ids": ["benzene", "pyridine", "thiophene"],
  "min_rings": 2,
  "max_rings": 3,
  "max_results": 10,
  "beam_width": 24,
  "max_heavy_atoms": 80
}
```

Increase the template alphabet or ring bound only after inspecting the first
results. Search returns verified draft candidates, not automatically preferred
research targets.

## Constraints

- Results may be aromatic or neutral quinoidal sp2 ring systems.
- Set `aromatic_only=true` to restrict results to RDKit-aromatic rings.
- Symmetry-equivalent edges are collapsed and canonical duplicates are removed.
- The search is bounded by ring count, heavy-atom count, beam width, expansion
  count, and result count.
- Aromatic C-C, C-N, and N-N bonds are valid fusion sites. Check each site's
  atom types, ring membership, and hydrogen counts.
- Structural validity is not synthesis feasibility or a target-property score.

## CReM database modes

The standard and ChEMBL33-derived CReM databases are v0. They support mutation,
growth, and linking. CReM ring closure requires v1; use MOLCANO for fused-ring
construction.
