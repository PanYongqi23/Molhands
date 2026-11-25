# Fragment library

MolHands uses two complementary fragment systems. They are not interchangeable.

## Bundled aromatic templates

`src/molhands/data/aromatic_templates.json` is a versioned library of common
aromatic rings, heterocycles, and fused-ring seeds. It currently contains 36
templates.

Every template is built and validated at startup. Its fusion sites are computed
from the molecular graph rather than hand-written atom-map strings. Aromatic
C-C, C-N, and N-N ring bonds are exposed, including bridgehead and non-peripheral
bonds. Each site records its bond-ring membership and anchor hydrogen counts.

Alternating heterocycles such as 1,3,5-triazine therefore expose C-N sites.
MOLCANO assembly and RDKit sanitization decide whether a selected pair produces
a valid structure. A chemically impossible combination raises a specific
fusion error instead of disappearing from the site list.

Agents should use template IDs and edge IDs:

```text
molhands_list_fragment_templates
molhands_register_template
molhands_fuse_candidate_with_template
molhands_search_fused_cores
```

MolHands translates a selected edge into MOLCANO shared-atom junction notation.
Agents do not need to write or repair those atom-map strings.

Shared-edge template operations create fused rings. For two complete rings or
larger fragments connected through a sigma bond or linker, register the
fragments as references and use the CReM-backed `link_fragments` operation.

Template search permits neutral quinoidal and other non-aromatic sp2 fused
systems by default. Set `aromatic_only=true` when the research question
specifically requires every ring to be RDKit-aromatic.

## Standard CReM database

The installer downloads this official CReM dataset when a suitable local
database is not already configured:

```text
chembl22_sa2_hac12.db.gz
```

- Source: CReM precompiled ChEMBL22 fragment database
- Creator: Pavel Polishchuk
- DOI: `10.5281/zenodo.16909329`
- License: CC BY 4.0
- Compressed size: 158,942,242 bytes
- Pinned MD5: `6bac771ed267af2fca415a1794781500`
- Default destination: `.molhands/crem_fragments.db`

The compressed archive is not committed to Git. The installer verifies its size
and MD5 before extraction, validates the extracted SQLite file with CReM, and
writes a metadata sidecar containing its SHA-256 hash.

The dataset is used under CC BY 4.0. MolHands records the DOI, filename, size,
checksum, and license in the install result and documentation.

The standard database is CReM v0. `mutate`, `grow`, and `link` are supported,
but CReM ring closure requires a v1 database. MolHands reports this explicitly
and directs fused-ring work to MOLCANO.

Manual installation:

```powershell
.\.venv\Scripts\molhands.exe data install-standard-fragment-db
```

Use an existing local database:

```powershell
.\.venv\Scripts\molhands.exe data use-fragment-db "E:\data\chembl.db" --scope all
```

Inspect the active configuration:

```powershell
.\.venv\Scripts\molhands.exe --profile chance data show
```

## CHANCE profile

The CHANCE workspace on this machine uses the existing CReM v0 database:

```text
E:\projects_data\impurity_parse\crem_fragment_dbs\chembl33_sa25_f5.db
```

The active path is stored in the git-ignored `.molhands/config.json`. The
installer also recognizes this legacy `impurity_parse` location as a discovery
candidate, but runtime selection comes from CLI configuration, environment
variables, or that workspace config.

CHANCE requires both MOLCANO and a real CReM database. If either is unavailable,
profile initialization fails instead of silently using a smoke-test library.

The CReM database supplies broad substituent and fragment context. MOLCANO
supplies the fused-ring construction that a v0 CReM database cannot perform.
