# Architecture

MolHands is a core library with protocol adapters, not an MCP-only application.

```text
Agent
  |
  +-- MCP server ------------------+
  |                                |
  +-- companion Agent Skill        |
                                   v
                            MolHands core
                    +-----------------------------+
                    | operation dispatch           |
                    | validation and provenance   |
                    | candidate registry           |
                    | atomic batch commit          |
                    +-------------+---------------+
                                  |
              +-------------------+------------------+----------------+
              |                   |                  |                |
            RDKit               CReM             MOLCANO       Template registry
       atom/bond/core      fragment edits     fragment overlap   ring/edge metadata
       graph validation    mutate/grow/link   fused-ring assembly bounded search
                           ring closure
```

## Core invariants

1. Models select operations; chemistry engines construct structures.
2. Every generated structure receives a candidate ID and structure hash.
3. A candidate is a draft until `commit_batch` succeeds.
4. References cannot be committed as new results.
5. Formal batches are atomic, structure-unique, and revalidated at commit time.
6. One verified candidate can enter at most one committed batch. Reusing it does
   not create a second proposal slot.
7. Operation provenance records backend, parameters, parents, and prior hashes.
8. The Agent Skill contains usage rules, not a duplicate implementation.
9. Ring templates expose graph-derived fusion edges; Agents never hand-write
   atom-map junction notation.
10. Combinatorial fused-core search is bounded by ring count, heavy-atom count,
    beam width, expansion count, and result count.
11. Multistep work is a chain of ordinary typed operations; each later step
    consumes the candidate ID returned by the preceding step.
12. Tetrahedral stereochemistry is edited explicitly and appears in candidate
    identity, inspection, and comparison output.

## Storage

The default workspace is `.molhands/` under the current working directory:

```text
.molhands/
|-- candidates.db
`-- crem_fragments.db
```

Override with `MOLHANDS_STATE_DIR`, `MOLHANDS_CREM_DB`, or
`MOLHANDS_FRAGMENT_SOURCE`.

`candidates.db` contains the candidate registry, committed batches, and a
unique `batch_candidates` relation that prevents a candidate from being
committed twice.

`config.json`, when present, selects the CReM databases used by configured
profiles. It is local state rather than tracked project configuration.

## MCP

The MCP server exposes MolHands operations and structured Pydantic records.
Template listing and fused-core search are first-class Agent tools.
State is persisted in SQLite so candidate IDs remain usable across tool calls.
The server exposes structured Pydantic output and an MCP `structured_content`
payload for Agent clients.

## Evaluation pipeline

The model benchmark is a separate consumer of the core rather than a second
molecular implementation:

```text
versioned task split
        |
        v
oracle-isolated context builder
        |
        +-- freeform adapter --> final SMILES
        |
        +-- checked adapter --> final SMILES + generic corrections
        |
      +-- rdkit_code adapter --> restricted RDKit subprocess
      |
      +-- rdkit_mcp adapter --> generic MCP tools
                                    + model-authored SMILES validation
      |
        `-- MolHands adapter --> typed operation --> MolHands core
                                      |
                                      v
                              verified candidates
        |
        v
independent oracle
        |
        v
results + raw calls + tool traces + replay
```

Evaluation invariants:

1. Task oracles, expected structures, and hidden operation arguments never enter
   model messages.
2. The MolHands arm may select operations and stable IDs but cannot submit a
   model-authored structure as a successful edit.
3. Each model, arm, and task records prompt version, seed, temperature, token
   usage, latency, raw response, and evaluation status.
4. Replay re-scores saved submissions without calling a model.
5. Development-split results are evidence for continued work. The separately
   frozen local-edit and ring-fusion holdouts each carry their own file hash and
   lock metadata.

Model transport supports both OpenAI-compatible Chat Completions and Responses
wire protocols. `--wire-api responses` maps messages to the Responses `input`,
uses `max_output_tokens`, and reads `output_text` content plus
`input_tokens_details`/`output_tokens_details`. This keeps the submission
adapters and oracle independent from whether a provider exposes
`/chat/completions` or `/responses`.

The application suite is a presentation and evaluation consumer of the same
core:

```text
frozen source tasks
        |
        v
12 application-context tasks (4 x P0/P1/P2)
        |
        +-- freeform / rdkit_mcp / molhands
        |
        v
paired scores + raw traces
        |
        +-- comparison chart
        +-- static HTML/SVG/PNG showcase
```

Application wrappers never replace or relax the underlying task oracle.
Generated material candidates remain drafts until batch commit, and downstream
property or synthesis claims belong outside MolHands.

See [EVALUATION.md](EVALUATION.md) for the protocol and current results.

## Distribution

Version 0.3.0a1 ships as one repository and one Python distribution:

```text
molhands package   Python core and backend adapters
molhands-mcp       console entry point, installed through the `mcp` extra
molhands           minimal administrative/debug console entry point
skills/molhands    companion Agent Skill distributed beside the package
benchmarks         deterministic baselines and model-evaluation assets
examples/applications  P0-P2 showcase generator
docs/assets/application_scenarios  generated publishable figures
```

This keeps installation and versioning simple. The MCP server remains a thin
protocol adapter so the core can later be split into a smaller package if
deployment needs diverge.
