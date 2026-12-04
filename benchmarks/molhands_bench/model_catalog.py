"""Fetch and freeze the provider's non-secret model catalog."""

from __future__ import annotations

import argparse
import json
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen

from .local_env import load_local_model_env

DEFAULT_BASE_URL = "https://llmapi.paratera.com/v1"
DEFAULT_OUTPUT = (
    Path(__file__).resolve().parents[1] / "paratera_models_20261202.json"
)


def fetch_model_catalog(
    *,
    base_url: str = DEFAULT_BASE_URL,
    api_key_env: str = "PARATERA_API_KEY",
) -> dict[str, Any]:
    load_local_model_env()
    api_key = os.getenv(api_key_env)
    if not api_key:
        raise RuntimeError(
            f"missing model API key; set {api_key_env} or configure *_FILE in .env"
        )
    request = Request(
        f"{base_url.rstrip('/')}/models",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "molhands-model-catalog/0.1",
        },
        method="GET",
    )
    with urlopen(request, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))
    raw_models = payload.get("data")
    if not isinstance(raw_models, list) or not raw_models:
        raise RuntimeError("provider returned an empty model catalog")

    models = []
    for raw in raw_models:
        if not isinstance(raw, dict) or not str(raw.get("id") or "").strip():
            continue
        models.append(
            {
                "id": str(raw["id"]).strip(),
                "mode": str(raw.get("mode") or "unspecified"),
                "owned_by": str(raw.get("owned_by") or "unknown"),
            }
        )
    models.sort(key=lambda item: item["id"].casefold())
    mode_counts: dict[str, int] = {}
    for model in models:
        mode = model["mode"]
        mode_counts[mode] = mode_counts.get(mode, 0) + 1
    return {
        "schema_version": "molhands-model-catalog.v1",
        "provider": "Paratera",
        "base_url": base_url.rstrip("/"),
        "api_key_env": api_key_env,
        "retrieved_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "model_count": len(models),
        "mode_counts": dict(sorted(mode_counts.items())),
        "models": models,
    }


def write_model_catalog(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    parser.add_argument("--api-key-env", default="PARATERA_API_KEY")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    payload = fetch_model_catalog(
        base_url=args.base_url,
        api_key_env=args.api_key_env,
    )
    write_model_catalog(args.output, payload)
    print(
        f"Wrote {payload['model_count']} models to {args.output}; "
        f"modes={payload['mode_counts']}"
    )


if __name__ == "__main__":
    main()
