# Third-party components

MolHands does not relicense third-party software.

| Component | Use | License / distribution |
| --- | --- | --- |
| RDKit | graph chemistry and validation | BSD-3-Clause |
| CReM | fragment mutation/growth/linking/ring closure | BSD-3-Clause |
| CReM ChEMBL fragment databases | optional downloaded fragment data by Pavel Polishchuk | CC BY 4.0, DOI `10.5281/zenodo.16909329` |
| MOLCANO | fused-fragment notation and assembly | installed separately from upstream |
| chemicalgof | MOLCANO converter dependency | MIT |
| t-SMILES | MOLCANO converter dependency | MIT |
| MCP Python SDK | Agent protocol | MIT |

MOLCANO upstream currently contains inconsistent license metadata:
`pyproject.toml` says Apache-2.0, while `LICENSE.md` states CC BY-NC-SA 4.0 for
original repository code unless otherwise noted. MolHands does not vendor
MOLCANO. Before redistributing a bundled MOLCANO package or using MOLCANO in a
commercial product, resolve that upstream ambiguity with its authors.

The MolHands repository itself is licensed under MIT. Optional dependencies
retain their own licenses.
