---
title: "Valid Is Not Correct: Evaluating Typed Molecular Operations for LLM Agents"
subtitle: "A reproducible interface study with candidate lineage and explicit stereochemistry"
authors:
  - "MolHands contributors"
date: "2026-12-04"
status: "workshop / short-paper draft; not peer reviewed"
---

# Abstract

Large language models can produce syntactically valid molecular strings while
failing to perform the requested structure edit. Conventional validation checks
whether a SMILES can be parsed and sanitized; it does not establish that the
output preserves the intended graph, stereochemistry, or rejection behavior. We
present MolHands, a typed molecular-operation layer between an LLM agent and
chemistry backends. The model proposes an operation and arguments, while RDKit,
CReM, or MOLCANO construct a candidate. MolHands then assigns a stable candidate
identifier, records parent lineage and provenance, exposes graph-derived atom,
bond, and fusion-edge identifiers, and commits only validated batches. We
evaluate the interface on a frozen 70-task matrix spanning local edits, safe
rejection, template-edge ring fusion, tetrahedral stereochemistry, and
multi-step trajectories, together with a separate 12-task application suite.
Across five models, MolHands completes all ring-fusion and stereochemistry tasks
in the unified matrix. The largest application gap is fused-ring construction,
where all three application-study models reach 4/4 with MolHands and at most
1/4 with either baseline. The evidence does not support a general superiority
claim over a competent generic RDKit tool surface: local-edit performance is
mixed, and multi-step success remains limited by model planning. The central
result is therefore an interface and evaluation result: separating intent from
structure construction reduces a class of semantic failures that ordinary
validity checks cannot detect.

# 1. Introduction

Tool-using language models can call search engines, code interpreters, and
domain-specific APIs [@yao2023react; @schick2023toolformer]. Chemistry agents
extend this pattern to synthesis planning, document retrieval, code execution,
and laboratory automation [@bran2024chemcrow; @boiko2023coscientist]. Their
reliability depends not only on whether a tool call succeeds, but also on
whether the result preserves the scientific meaning of the request.

Molecular structure editing exposes this distinction sharply. A model can
return a SMILES string that RDKit parses successfully while changing a different
atom, creating an incorrect ring topology, or representing the opposite
enantiomer. Prior work has shown that language models struggle with chemistry
knowledge and chemistry code [@castro2023chemistry; @white2023code]. A generic
validity check addresses an important failure mode but leaves semantic
instruction-to-structure fidelity unresolved.

MolHands changes the trust boundary. The model does not need to author the final
structure as text. It selects a typed operation such as `mutate_atom`,
`set_atom_stereocenter`, or `fuse_candidate_with_template` and supplies stable
identifiers returned by the system. A chemistry backend constructs and validates
the candidate. Each draft records its parent, canonical identity, backend,
parameters, and observed graph difference. A candidate becomes a formal result
only after an atomic batch commit.

Our contributions are:

1. a typed molecular-operation layer with stable candidate lineage, graph-derived
   edit identifiers, provenance, and atomic batch semantics;
2. a reproducible paired evaluation of free-form SMILES, checked SMILES,
   model-authored RDKit code, a generic RDKit MCP control, and MolHands;
3. a frozen multi-family matrix that separates task families where typed
   operations are decisive from those where the interface substantially
   overlaps with existing tools;
4. a candid failure analysis showing that tool contracts improve edit fidelity
   but do not replace model planning.

# 2. Related Work

## Tool use and scientific agents

ReAct interleaves reasoning and actions in external environments
[@yao2023react], while Toolformer studies self-supervised acquisition of API
calls [@schick2023toolformer]. ChemCrow integrates expert chemistry tools with
an LLM [@bran2024chemcrow], and Coscientist combines language models with
documentation search, code execution, and cloud-lab automation
[@boiko2023coscientist]. These systems demonstrate the breadth of tool-augmented
chemical workflows. Our focus is narrower and complementary: the contract
between a model and a structure-construction backend.

## Chemistry representations and toolkits

RDKit provides cheminformatics primitives for parsing, sanitization,
canonicalization, graph operations, and stereochemistry [@rdkit]. SMILES is a
line notation rather than a stable interface for multi-step editing because atom
ordering can change across serialization. PubChem provides source structures for
the real-molecule evaluation set [@pubchem2023]. CReM supports
chemically constrained fragment mutations [@crem2020]. MolHands wraps these
engines rather than replacing their chemistry validation.

## Protocol adapters

The Model Context Protocol (MCP) standardizes tool discovery and invocation for
LLM applications [@anthropic2024mcp]. A generic chemistry MCP can expose useful
local operations. MolHands is also available through MCP, but its core contract
adds candidate identity, lineage, provenance, templates, fusion edges, and
batch atomicity. This distinction motivates the generic RDKit MCP control used
below.

# 3. MolHands

## 3.1 Operation contract

An edit starts from a registered reference, a template seed, or an existing
candidate. The model receives the current structure together with stable atom,
bond, or fusion-edge identifiers. It returns a typed operation and arguments.
The backend constructs a candidate, which remains a draft until commit.

The stable invariants are:

- model-authored canonical SMILES is not treated as a formal result;
- every generated structure receives a candidate ID and canonical hash;
- later steps consume candidate IDs rather than a re-serialized structure;
- unchanged and duplicate structures are rejected;
- formal batches are atomic, revalidated, and structure-unique;
- operation provenance records backend, parameters, parents, and prior hashes.

The stable RDKit-only core covers atom mutation, bond-order changes,
substructure replacement, R/S assignment, inversion, and clearing. CReM
fragment operations and MOLCANO fused-ring operations are optional experimental
backends. MOLCANO edge-level fusion accepts graph-derived edge IDs rather than
model-authored junction notation.

## 3.2 Why generated artwork is separated from scientific data

Promotional illustrations in this project are marked as editorial artwork and
recorded with model, prompt, seed, and adaptation metadata. All quantitative
figures are generated from frozen result JSON. All molecular structures are
rendered from canonical SMILES with RDKit. This separation prevents an image
model from introducing unverifiable molecular or numerical content.

# 4. Evaluation

## 4.1 Task families

The unified matrix contains 70 tasks:

| Family | Tasks | Evaluation target |
| --- | ---: | --- |
| Atom edit | 7 | Exact element change at a stable atom ID |
| Bond edit | 7 | Exact bond-order change |
| Substructure replacement | 7 | Target graph with the intended replacement |
| Safe rejection | 7 | Correct rejection type and rationale |
| Template-edge ring fusion | 12 | Exact C-C, C-N, or N-N shared-edge topology |
| Tetrahedral stereochemistry | 15 | Exact R/S edit or fail-closed rejection |
| Multi-step edit | 15 | Final structure after two or three dependent steps |

The real-molecule local-edit split contains 28 tasks from 14 PubChem structures
across non-fullerene acceptors, TADF emitters, electrolytes, natural products,
sugars, lipids, and peptides. The application suite contains four tasks each
for materials fused-ring construction, literature-style structure audit, and
chiral analog safety.

## 4.2 Compared interfaces

| Arm | What the model may return |
| --- | --- |
| Free-form | Final SMILES or rejection text |
| Checked | SMILES with up to two validity-feedback corrections |
| RDKit code | A short RDKit script run in a restricted subprocess |
| Generic RDKit MCP | Stateful local RDKit tools and model-authored complete SMILES |
| MolHands | One typed operation and its arguments |

All arms receive the same instruction and parent structure. Temperature is
zero, and semantic corrections are capped at two. Task oracles, expected
structures, and hidden operation arguments never enter model prompts. Replay
scores saved submissions without another API call.

The primary local-edit result pools three models and three seeds, yielding 84
evaluations per model-arm cell. The unified cross-family matrix uses seed zero
because greedy model outputs are not independent repetitions. The application
study is a one-seed presentation study with four tasks per scenario.

# 5. Results

## 5.1 Unified matrix

![MolHands semantic success across the frozen matrix](../reports/release_assets/fig2_model_matrix.png)

*Figure 1. MolHands success by model and task family on the 70-task seed-zero
matrix. Ring fusion and stereochemistry are complete for all five models; the
remaining differences are concentrated in multi-step execution.*

| Model | Free-form | Checked | RDKit code | Generic MCP | MolHands |
| --- | ---: | ---: | ---: | ---: | ---: |
| DeepSeek-V4.1-Flash | 19/70 | 21/70 | 42/70 | 37/70 | 70/70 |
| Qwen3.8-Flash | 30/70 | 30/70 | 39/70 | 37/70 | 70/70 |
| GLM-4-FlashX | 7/70 | 7/70 | 3/70 | 24/70 | 60/70 |
| GPT-5.5 | 51/70 | 49/70 | 51/70 | 42/70 | 69/70 |
| GPT-5.6-Luna | 47/70 | 50/70 | 45/70 | 48/70 | 67/70 |

These results support a substantial improvement over final free-form structure
generation. They do not establish uniform superiority over the generic MCP
control. On the 28-task local-edit holdout, DeepSeek ties generic MCP at 81/84,
Qwen's MCP result is stronger at 84/84 versus 79/84, and GLM's MolHands result
is stronger at 78/84 versus 69/84. The surfaces therefore overlap where both
expose ordinary local edits.

## 5.2 Ring fusion and stereochemistry

On the separate ring-fusion holdout, each primary model reaches 36/36 with
MolHands over three seeds. The strongest non-MolHands result is DeepSeek RDKit
code at 8/36; generic MCP reaches 0/36 for all three primary models when asked
to author a complete fused SMILES.

All five models complete 15/15 tetrahedral stereochemistry tasks with MolHands.
In contrast, the best aggregate non-MolHands result is 39/75 for generic MCP.
This is consistent with the failure shown in Figure 2: a string can parse yet
encode the opposite CIP assignment.

## 5.3 Multi-step behavior

MolHands scores 61/75 in the multi-step family, dominated by GLM's 5/15.
DeepSeek and Qwen complete 15/15; GPT-5.5 reaches 14/15 and GPT-5.6-Luna
12/15. The tool contract provides state continuity and actionable failures, but
it cannot force a model to choose the correct next operation. This negative
result is central to interpreting the system: a typed interface reduces
structure-construction ambiguity, not planning ambiguity.

## 5.4 Application study

![Application-scenario comparison](../reports/release_assets/fig4_application_scenarios.png)

*Figure 2. Paired application comparison. MolHands solves all 12 tasks for all
three models. The materials fused-ring subset contains the clearest gap.*

| Model | Free-form | Generic RDKit MCP | MolHands |
| --- | ---: | ---: | ---: |
| GLM-4-FlashX | 1/12 | 3/12 | 12/12 |
| Qwen3.8-Flash | 4/12 | 6/12 | 12/12 |
| GPT-6-Astra | 8/12 | 8/12 | 12/12 |

P1 literature-style local edits approach saturation for a strong model using a
generic RDKit tool. MolHands adds candidate lineage and explicit diffs in that
setting, but the application study does not show a unique local-edit
capability. Materials fusion remains the clearest applied separation.

# 6. Failure Analysis

![Structure-level case analysis](../reports/release_assets/fig3_case_studies.png)

*Figure 3. Realized structure cases. Ring-fusion and stereochemistry examples
show valid strings that fail the semantic task.*

Three recurring failures motivate the interface:

1. **Correct syntax, wrong graph.** A model-authored fused SMILES sanitizes but
   adds a charge or changes the shared-edge topology.
2. **Correct-looking stereochemical text, wrong CIP result.** `@` and `@@` are
   local serialization details; the requested outcome is an R/S assignment.
3. **Lost state across steps.** A model repeats an operation on the original
   structure, or repeats a successful operation without producing a new
   candidate.

MolHands converts these into typed arguments, stable IDs, backend rejection, and
recorded graph differences. It reduces ambiguity but does not remove the need
for planning and inspection.

# 7. Discussion

The strongest defensible claim is that MolHands improves instruction-to-structure
fidelity for operations where stable identifiers and explicit graph semantics
matter. The weakest claim is that the system is universally better than a
well-designed RDKit MCP. Our matrix contradicts the latter claim on several
local-edit and multi-step cells.

A second distinction is between structure construction and scientific merit.
MolHands can generate a valid candidate and preserve provenance. It cannot
establish synthesizability, binding affinity, device performance, or novelty;
those properties must be evaluated by separate models, simulations, or
experiments.

# 8. Limitations

- The unified cross-family matrix uses seed zero; its task-arm cells are not
  independent repeated observations.
- The 12-task ring-fusion holdout covers explicit template edges but not
  arbitrary bridgehead or every fused topology.
- CReM growth, linking, and ring closure are not yet evaluated in a frozen
  hidden set.
- The multi-step set uses two or three RDKit-core operations and does not test
  branching scientific plans.
- The application study has one seed and four tasks per scenario.
- The current public model-specific results are not a leaderboard.

The most important missing experiment is an ablation that keeps typed chemistry
tools but removes stable lineage, candidate IDs, provenance, or atomic batch
semantics. Such an ablation is required before attributing improvements
specifically to those features.

# 9. Reproducibility and Availability

Task files, lock hashes, prompts, raw responses, tool traces, candidate records,
and replay inputs are stored with the project. Deterministic oracle, direct
operation, parent-copy, shuffled-target, and invalid-structure controls validate
the task and scoring pipeline. Model calls are not required to replay saved
submissions.

The software exposes a Python API, an MCP adapter, and a companion Agent Skill.
The implementation and evaluation are released under the project's MIT license,
subject to the licenses of optional third-party backends.

# References

::: {#refs}
:::
