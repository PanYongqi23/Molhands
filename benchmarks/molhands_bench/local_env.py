"""Load local model credentials without committing secrets."""

from __future__ import annotations

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_ENV_PATH = PROJECT_ROOT / ".env"


def load_local_model_env(
    path: str | Path | None = None,
    *,
    override: bool = False,
) -> list[str]:
    """Load simple KEY=VALUE entries and resolve matching ``*_FILE`` values.

    Returns only the environment variable names that were loaded. Values and
    filesystem contents are never included in diagnostics.
    """

    target = Path(path) if path is not None else DEFAULT_ENV_PATH
    if not target.exists():
        return []

    entries: dict[str, str] = {}
    for raw_line in target.read_text(encoding="utf-8-sig").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
            value = value[1:-1]
        if key:
            entries[key] = value

    file_values: dict[str, str] = {}
    for key, value in entries.items():
        if not key.endswith("_FILE") or not value:
            continue
        key_path = Path(value)
        if not key_path.is_absolute():
            key_path = target.parent / key_path
        if not key_path.exists():
            continue
        secret = key_path.read_text(encoding="utf-8-sig").strip()
        if secret:
            file_values[key[: -len("_FILE")]] = secret

    loaded: list[str] = []
    for key, value in {**entries, **file_values}.items():
        if not value or key.endswith("_FILE"):
            continue
        if override or key not in os.environ:
            os.environ[key] = value
            loaded.append(key)
    for key, value in file_values.items():
        if override or key not in os.environ:
            os.environ[key] = value
            if key not in loaded:
                loaded.append(key)
    return loaded
