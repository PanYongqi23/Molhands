# Purpose and positioning

MolHands is a reliability layer between an AI agent and molecular chemistry
toolkits.

An agent is good at proposing what to investigate, but a chain of generated
tokens is not a safe representation of a molecular structure. A model can write
"replace one fluorine with chlorine" while returning an unchanged structure, or
return a valid structure that implements a completely different edit.

MolHands changes the interface:

```text
agent chooses an operation
chemistry backend creates a structure
MolHands validates the result and assigns a candidate ID
agent inspects and selects verified candidates
MolHands atomically commits a formal batch
```

## What MolHands is for

- giving Agent tool calls that manipulate molecular structures;
- preventing prose-to-structure drift;
- supporting local edits without hiding larger scaffold operations;
- editing tetrahedral R/S stereochemistry through explicit operations;
- chaining multiple typed edits through stable candidate IDs;
- supporting fragment linking and fused-ring assembly;
- combining a small curated aromatic alphabet into larger fused-ring topologies;
- preserving candidate lineage and validation evidence;
- providing one uniform interface over multiple chemistry engines;
- making one installable project usable through Python, MCP, and a companion
  Agent Skill.

## Application scenarios

The public examples now include three end-to-end contexts:

| Scenario | Typical request | MolHands output |
| --- | --- | --- |
| P0 materials | Extend a known aromatic core into fused-ring candidates | Validated, deduplicated candidates and a committed batch |
| P1 literature audit | Turn a paper or patent edit claim into the claimed structure | Exact edit, actual graph diff, or a fail-closed rejection |
| P2 chiral analog | Assign, invert, clear, or audit R/S stereochemistry | CIP-aware candidate lineage and stereochemical change records |

These scenarios separate structure construction from downstream science.
Candidates from P0 can be sent to an external property model or DFT, but
MolHands does not claim that a valid or novel topology has better device
performance or that it can be synthesized.

A frozen 12-task application study compares free-form SMILES, a conventional
RDKit MCP surface, and MolHands. On the evaluated GLM, Qwen, and GPT-6 models,
MolHands scored `12/12`; the strongest non-MolHands result was `8/12`. The
clearest gap is fused-ring construction. Ordinary local edits remain
overlapping capability: on simple literature-style edits, a strong model using
a generic RDKit tool can already perform well.

See [APPLICATION_SCENARIOS.md](APPLICATION_SCENARIOS.md) for the protocol,
results, figures, and limitations.

## What MolHands is not

- it does not decide whether a molecule is experimentally synthesizable;
- it is not a property predictor or a replacement for T1/T2/T3;
- it is not an autonomous research agent;
- it does not treat a model-authored SMILES as verified evidence.

## Relationship to a generic RDKit MCP

A generic RDKit MCP can expose the same atom, bond, and substructure edits as
MolHands. Those local operations are overlapping surfaces, so a local-edit
benchmark alone should not be interpreted as an overall ranking. MolHands adds a
cross-operation candidate registry, stable IDs, provenance, atomic batch
semantics, and optional fused-ring construction. It is also a Python core with
MCP as one adapter, not an MCP-only application.

The reverse containment claim is not established either. A sufficiently
extended chemistry MCP could implement MolHands-like lineage and fusion tools,
but the benchmark's deliberately generic `rdkit_mcp` control does not expose
MOLCANO's template-edge semantics, candidate lineage, provenance, or batches.
It can submit a model-authored complete SMILES through `rdkit_apply_smiles`,
which makes raw fused-structure generation a fair comparison.

## Optional backends

The `general` profile can run the stable core with RDKit alone. CReM fragment
operations and MOLCANO fused-ring operations are installed separately and are
reported as optional backend capabilities.

The `chance` profile is retained for compatibility with existing research
workspaces and requires both backends. It is not the default public interface.

MOLCANO model weights are not required for deterministic construction. The
converter and shared-atom assembly path work without a checkpoint. Model weights
affect proposal generation, while MolHands still validates every resulting
structure.
