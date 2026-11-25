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

## Operations

| Operation | Meaning | Backend |
| --- | --- | --- |
| `register_reference` | import a known starting structure; cannot be committed as a new result | RDKit |
| `replace_substructure` | replace SMARTS-matched atoms with a supplied fragment | RDKit |
| `mutate_atom` | change one atom element by atom index | RDKit |
| `change_bond` | change one existing bond order | RDKit |
| `mutate_fragment` | chemically constrained fragment replacement | CReM |
| `grow_fragment` | grow a structure with a fragment | CReM |
| `link_fragments` | connect two structures through a linker from the fragment library | CReM |
| `make_cycle` | create a ring closure | CReM |
| `decompose_structure` | expose MOLCANO fragments with junction tags | MOLCANO |
| `fuse_fragments` | merge fragments via shared atom-map labels | MOLCANO |
| `commit_batch` | atomically validate and accept a batch | MolHands |

For `fuse_fragments`, identical atom-map numbers across fragments denote the
same atom in the assembled structure. Sharing a bonded atom pair therefore
produces a fused ring rather than a new single bond.

The backend checks every fragment before assembly. Each fragment must be one
connected MOLCANO fragment, contain positive atom-map junction tags, and connect
transitively to every other fragment through shared tags. An unchanged assembly
that reproduces a known structure is discarded as a duplicate.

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
- MOLCANO operations fail in the `chance` profile when MOLCANO is unavailable.
