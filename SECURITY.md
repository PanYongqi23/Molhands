# Security policy

## Supported versions

Security fixes are provided for the latest published developer-preview release.
Older preview versions may be asked to upgrade before a fix is backported.

## Reporting a vulnerability

Do not open a public issue for a credential leak, arbitrary-code-execution
bypass, workspace escape, or other security-sensitive report.

Use GitHub's private vulnerability reporting flow for the repository. Include:

- the affected version and component;
- a minimal reproduction;
- whether model credentials, local files, or process execution are involved;
- any known mitigations.

## Credential handling

Never commit a provider API key. MolHands reads secrets from process environment
variables or ignored local `*_FILE` locations. If a key is exposed, rotate it
before removing it from history.

## Untrusted models and code

MolHands does not execute arbitrary model-authored Python as part of the core
operation contract. The optional RDKit-code evaluation arm uses a restricted
subprocess, import policy, and timeout. Treat any local MCP or benchmark run as
code execution from an untrusted source and isolate it accordingly.
