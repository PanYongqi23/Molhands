# Public scope and operation maturity

This page defines what the public MolHands package supports, which capabilities
are optional, and which operations are still experimental.

## Chemical scope

The stable core targets one connected organic or small-molecule graph with
explicitly supported elements:

`H`, `B`, `C`, `N`, `O`, `F`, `Si`, `P`, `S`, `Se`, `Cl`, `Br`, `I`.

The core supports neutral and charged structures when RDKit can sanitize them.
It rejects disconnected mixtures, unsupported elements, and structures with
unpaired electrons.

The public core supports tetrahedral R/S assignment, inversion, and clearing on
RDKit-recognized stereocenters. It preserves stereochemistry during other graph
edits and returns explicit stereochemical changes in inspection and comparison
records. Double-bond E/Z editing, axial chirality, and general stereochemical
inference remain future work. The core does not provide reaction prediction,
tautomer normalization, conformer generation, polymers, metal complexes, or
multi-component salts. Charged structures are accepted when RDKit sanitizes
them; charge preservation is tested on phospholipid edits.

Structural validity is not a claim of experimental synthesizability.

## Application showcase scope

The public application suite demonstrates three uses of the same operation
layer:

- material-style fused-ring candidate construction from a known aromatic core;
- paper/patent structure-claim verification;
- tetrahedral chiral analog editing and audit.

The material example may construct and batch candidates, but it does not
predict HOMO/LUMO, emission, device efficiency, stability, toxicity,
synthesizability, or experimental utility. Those claims require a separately
versioned external model, simulation, or experiment.

The literature example checks whether an operation produces the requested
structure or an explicit rejection. It does not validate the truth of the
source publication or patent.

The chiral example edits and verifies tetrahedral CIP assignment. It does not
extend to double-bond E/Z, axial, or helical stereochemistry.

See [APPLICATION_SCENARIOS.md](APPLICATION_SCENARIOS.md).

## Stable core operations

These operations require only the base installation:

| Operation | Status | Backend |
| --- | --- | --- |
| `validate_smiles` | Stable | RDKit |
| `register_reference` | Stable | RDKit |
| `mutate_atom` | Stable | RDKit |
| `change_bond` | Stable | RDKit |
| `replace_substructure` | Stable | RDKit |
| `invert_atom_stereocenter` | Stable | RDKit |
| `set_atom_stereocenter` | Stable | RDKit |
| `clear_atom_stereocenter` | Stable | RDKit |
| `inspect_candidate` | Stable | MolHands |
| `compare_candidates` | Stable | MolHands |
| `list_fragment_templates` | Stable | MolHands |
| `register_template` | Stable | MolHands |
| `commit_batch` | Stable | MolHands |
| `list_batches` | Stable | MolHands |

## Optional backend operations

### CReM fragment operations

Install with `pip install "molhands[crem]"` and configure a fragment database.

| Operation | Status | Notes |
| --- | --- | --- |
| `mutate_fragment` | Experimental | Results depend on the configured database |
| `grow_fragment` | Experimental | Results depend on the configured database |
| `link_fragments` | Experimental | Results depend on the configured database |
| `make_cycle` | Experimental | Requires a CReM v1 database |

The standard downloadable ChEMBL CReM database is v0. It supports mutation,
growth, and linking; it does not support CReM ring closure.

### MOLCANO fused-ring operations

MOLCANO is installed separately from its upstream repository.

| Operation | Status | Notes |
| --- | --- | --- |
| `decompose_structure` | Experimental | MOLCANO junction notation |
| `fuse_fragments` | Experimental | Exact shared-atom-map assembly |
| `fuse_candidate_with_template` | Experimental | Edge-level fused-ring construction |
| `search_fused_cores` | Experimental | Bounded combinatorial search |

The MOLCANO-derived operations are validated for the bundled template library
and tested fused-ring cases. The wider chemical space, charged fusion products,
and learned MOLCANO proposal models remain research areas.

## Legacy research profile

The `chance` profile is retained for compatibility with existing research
workspaces. It requires both CReM and MOLCANO and should be treated as a
backend-specific integration rather than the default public interface. New
integrations should use the `general` profile and select optional operations
explicitly.

## Out of scope

- experimental synthesis feasibility;
- reaction condition prediction;
- 3D geometry editing;
- conformer generation;
- arbitrary periodic-table coverage;
- double-bond E/Z, axial, or helical stereochemical editing;
- disconnected salts or mixtures as committed candidates;
- learned property optimization or autonomous research planning.
