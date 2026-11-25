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

## CHANCE profile

The CHANCE non-fullerene acceptor project uses the `chance` profile. In that
profile MOLCANO is mandatory because fused-ring decomposition and shared-edge
assembly are part of the core task. Other projects can use the `general`
profile without MOLCANO.

MOLCANO model weights are not required for deterministic construction. The
converter and shared-atom assembly path are active without a checkpoint.
Weights only change how a model proposes MOLCANO sequences; MolHands still
validates every proposed structure afterward.
