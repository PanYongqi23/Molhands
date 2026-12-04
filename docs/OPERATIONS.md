# Operation contract

## Draft versus committed candidate

An operation such as `fuse_fragments` returns a verified draft. It is not part of
the formal result set until it is passed to `commit_batch`.

The canonical SMILES in a returned record is created by MolHands and should be
treated as display/provenance data. Agents should pass `candidate_id`, not a
retyped SMILES, to later operations.

`inspect_candidate` also returns stable atom and bond indices computed from the
stored canonical structure. `mutate_atom` and `change_bond` should use those
indices, not indices guessed from a differently ordered SMILES.

For stereochemistry, use the atom index returned by `inspect_candidate`. Its
`cip_code` and `stereocenter` fields identify assigned R/S centers, while
`potential_stereocenter` identifies an unassigned atom that can accept R/S
configuration.
`invert_atom_stereocenter` requires an already assigned center;
`set_atom_stereocenter` can assign R or S to an unassigned or oppositely
assigned tetrahedral center; and `clear_atom_stereocenter` removes the selected
assignment. These operations reject achiral atoms and unchanged results.

`compare_candidates` reports `stereo_changed` and a per-atom
`stereo_changes.atom_centers` list. Isomeric SMILES remain part of candidate
identity, so enantiomers receive different candidate IDs and structure hashes.
When the heavy-atom graph also changed, atom indices from the two candidates
are not assumed to be comparable; `indices_comparable` is false and the
operation provenance keeps the edited atom index.

The same inspection returns the candidate's currently available `fusion_edges`.
Those IDs are the valid values for `fuse_candidate_with_template`.

## Operations

| Operation | Meaning | Backend | Status |
| --- | --- | --- | --- |
| `register_reference` | import a known starting structure; cannot be committed as a new result | RDKit | Stable |
| `replace_substructure` | replace SMARTS-matched atoms with a supplied fragment | RDKit | Stable |
| `mutate_atom` | change one atom element by atom index | RDKit | Stable |
| `change_bond` | change one existing bond order | RDKit | Stable |
| `invert_atom_stereocenter` | invert one assigned tetrahedral R/S center | RDKit | Stable |
| `set_atom_stereocenter` | assign one tetrahedral center to R or S | RDKit | Stable |
| `clear_atom_stereocenter` | remove one assigned tetrahedral R/S center | RDKit | Stable |
| `mutate_fragment` | chemically constrained fragment replacement | CReM | Experimental |
| `grow_fragment` | grow a structure with a fragment | CReM | Experimental |
| `link_fragments` | connect two structures through a linker from the fragment library | CReM | Experimental |
| `make_cycle` | create a ring closure | CReM | Experimental |
| `decompose_structure` | expose MOLCANO fragments with junction tags | MOLCANO | Experimental |
| `fuse_fragments` | merge fragments via shared atom-map labels | MOLCANO | Experimental |
| `list_fragment_templates` | list ring templates and graph-derived fusion edges | MolHands | Stable |
| `register_template` | register a template as a research reference | RDKit | Stable |
| `fuse_candidate_with_template` | fuse one selected template edge to one candidate edge | MOLCANO | Experimental |
| `search_fused_cores` | build a bounded, deduplicated fused-core set | MOLCANO | Experimental |
| `commit_batch` | atomically validate and accept a batch | MolHands | Stable |

See [public scope](SCOPE.md) for the supported chemical boundary and optional
install combinations.

For `replace_substructure`, `old_smarts` is a query copied from the request and
`new_fragment_smiles` is a complete connected replacement. A neutral element
substituent uses its ordinary unbracketed SMILES symbol (`N`, `O`, `F`, `Cl`);
`[N]` means a radical. `replace_all=false` (the default) replaces one matching
site per returned candidate, while `true` replaces every match. The optional
`limit` caps the number of returned candidates and does not choose a site.

For `fuse_fragments`, identical atom-map numbers across fragments denote the
same atom in the assembled structure. Sharing a bonded atom pair therefore
produces a fused ring rather than a new single bond.

The backend checks every fragment before assembly. Each fragment must be one
connected MOLCANO fragment, contain positive atom-map junction tags, and connect
transitively to every other fragment through shared tags. An unchanged assembly
that reproduces a known structure is discarded as a duplicate.

The junction atoms on both sides must have matching element types. The assembled
output must also contain the complete fragment-union atom count; this prevents
MOLCANO from silently treating a partial merge as success.

## Template-guided fused rings

`list_fragment_templates` returns each template's canonical SMILES, ring count,
heavy-atom count, tags, and fusion edges. Edge IDs are derived from the canonical
molecular graph. Aromatic C-C, C-N, and N-N bonds are exposed, including
bridgehead and non-peripheral edges. Each edge records `bond_ring_membership` and
`anchor_hydrogens`; chemistry validation decides whether a selected pairing is
realizable.

`fuse_candidate_with_template` performs one explicit edge-level fusion. The
backend translates both selected sites into MOLCANO notation, tries both
orientations for asymmetric C-N/N-C sites, assembles the structure, removes
junction tags, sanitizes it, and records both site IDs. Ring atoms must remain
sp2, but they do not all need to pass RDKit's aromaticity model.

`search_fused_cores` expands a bounded frontier. It accepts a template or
candidate seed, an extension-template subset, ring bounds, a beam width, a
heavy-atom limit, a result limit, and an optional `aromatic_only` switch.
Symmetry-equivalent edges are collapsed and canonical duplicates are discarded.
By default results may be quinoidal/non-aromatic but must remain all-ring and
sp2; `aromatic_only=true` applies the stricter all-aromatic filter.

## Reading the evidence

- A text diff of two SMILES strings is not chemically meaningful because the
  same molecule can have several SMILES orderings.
- A graph diff compares canonical molecule properties: added and removed
  elements, atom counts, bond-type counts, ring counts, and Morgan-fingerprint
  similarity. It is an aggregate check, not an atom-by-atom correspondence.
- Local operations also record `actual_diff`, so an Agent can see what the
  backend actually changed instead of trusting the operation description.
- A valid graph is not evidence of experimental synthesizability.

## Failure behavior

MolHands fails closed:

- an invalid RDKit structure is not stored;
- an unchanged operation result is not accepted as a new candidate;
- duplicate canonical structures are not stored again;
- repeated IDs or structures within a batch are rejected;
- a candidate already committed in another batch is rejected;
- malformed or unassemblable MOLCANO fragments are rejected;
- Strict backend profiles fail when their required MOLCANO or CReM backend is
  unavailable.
