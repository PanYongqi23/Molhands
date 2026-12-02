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
- supporting fragment linking and fused-ring assembly;
- combining a small curated aromatic alphabet into larger fused-ring topologies;
- preserving candidate lineage and validation evidence;
- providing one uniform interface over multiple chemistry engines;
- making one installable project usable through Python, MCP, and a companion
  Agent Skill.

## What MolHands is not

- it does not decide whether a molecule is experimentally synthesizable;
- it is not a property predictor or a replacement for T1/T2/T3;
- it is not an autonomous research agent;
- it does not treat a model-authored SMILES as verified evidence.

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
