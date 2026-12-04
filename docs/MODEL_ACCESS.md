# Model access and provider catalog

## Paratera endpoint

The verified OpenAI-compatible provider configuration is:

| Field | Value |
| --- | --- |
| Provider | Parallel Intelligence Cloud / Paratera |
| Base URL | `https://llmapi.paratera.com/v1` |
| Chat endpoint | `https://llmapi.paratera.com/v1/chat/completions` |
| Authentication | `Authorization: Bearer $PARATERA_API_KEY` |
| Catalog endpoint | `https://llmapi.paratera.com/v1/models` |

`benchmarks/paratera_models_20261202.json` is the frozen snapshot checked with
the authenticated catalog endpoint on 2026-12-02. It contains 93 model IDs:

- 68 chat/completion models;
- 18 image or other model IDs without a returned mode;
- 3 image-generation models;
- 2 embedding models;
- 1 audio-transcription model;
- 1 video-generation model.

The MolHands evaluation uses chat-completion models. The catalog includes the
Qwen, DeepSeek, GLM, Kimi, MiniMax, Baichuan, and other model families available
from the account. A model not present in `paratera_model_profiles.json` can
still be run directly with `model-run` and its catalog ID.

## Credential discovery

The project supports the same local pattern used by the companion `chance`
project:

```text
molhands/
|-- .env
`-- .secrets/
    `-- paratera_api_key.txt
```

In this workspace, `.env` contains:

```text
PARATERA_API_KEY_FILE=.secrets/paratera_api_key.txt
```

Both `.env` and `.secrets/` are ignored by Git. A fresh checkout should copy
`.env.example` to `.env` and either set `PARATERA_API_KEY` or point
`PARATERA_API_KEY_FILE` at its local secret file. Never commit either the key
or the populated secret file.

The model client loads `.env` automatically and resolves `*_FILE` variables.
It never writes loaded values to run artifacts or diagnostics.

## Inspect or refresh the catalog

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench.model_catalog `
  --output benchmarks\paratera_models_20261202.json
```

List chat models in the frozen snapshot:

```powershell
$catalog = Get-Content benchmarks\paratera_models_20261202.json -Raw |
  ConvertFrom-Json
$catalog.models |
  Where-Object mode -eq chat |
  Select-Object -ExpandProperty id |
  Sort-Object
```

## Use a catalog model

The curated profiles retain the request flags and prices needed for the
current comparison. To use a catalog model outside that list, pass its exact
catalog ID to `model-run`:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench model-run `
  --tasks benchmarks\molhands_bench\data\test_ring_fusion_tasks.jsonl `
  --model Qwen3.8-Max `
  --base-url https://llmapi.paratera.com/v1 `
  --api-key-env PARATERA_API_KEY `
  --arms molhands `
  --workers 4
```

When `model-suite` is used with a profile file, `--models` filters the checked-in
profiles by exact model ID instead of silently running every profile.

## GPT profile

GPT evaluations use a provider-neutral profile rather than borrowing the
Paratera key:

```text
benchmarks/gpt_model_profiles.json
```

The profile contains the previously evaluated model IDs `gpt-5.6-luna` and
`gpt-5.5`, but resolves its endpoint from `OPENAI_BASE_URL` and its credential
from `OPENAI_API_KEY`. Neither value is stored in the repository. Check it
without making a model call:

```powershell
Get-Content benchmarks\gpt_model_profiles.json
```

Run the GPT five-arm suite with:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench model-suite `
  --tasks benchmarks\molhands_bench\data\test_tasks.jsonl `
  --profile-file benchmarks\gpt_model_profiles.json `
  --seeds 0 `
  --arms freeform,checked,rdkit_code,rdkit_mcp,molhands `
  --output benchmarks\results\model_suites\gpt-final
```

Do not place an OpenAI key in the profile. The profile loader and model client
load populated values from the process environment or the ignored local `.env`
file only.

## Responses-compatible endpoint

Some Codex/GPT endpoints expose the OpenAI Responses protocol at `/responses`
instead of Chat Completions. Use `--wire-api responses` for those providers:

```powershell
$env:MOLHANDS_RESPONSES_BASE_URL = "https://provider.example/codex"
$env:MOLHANDS_MODEL_API_KEY = "<local-secret>"

.\.venv\Scripts\python.exe -m benchmarks.molhands_bench model-run `
  --tasks benchmarks\molhands_bench\data\test_application_tasks.jsonl `
  --model gpt-6-astra `
  --base-url $env:MOLHANDS_RESPONSES_BASE_URL `
  --api-key-env MOLHANDS_MODEL_API_KEY `
  --wire-api responses `
  --extra-body-json '{"reasoning":{"effort":"low"}}' `
  --arms freeform,rdkit_mcp,molhands `
  --seed 0 `
  --output benchmarks\results\model_runs\application-gpt6
```

The Responses adapter maps chat-style messages to the Responses `input` field,
`max_tokens` to `max_output_tokens`, and JSON-object mode to
`text.format`. It records input/output token usage from
`input_tokens_details` and `output_tokens_details` when the provider returns
them. Provider-specific fields such as `reasoning` remain in `extra_body`.
