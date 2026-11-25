"""Per-workspace configuration for local molecular data sources."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Literal

from pydantic import BaseModel

CONFIG_FILENAME = "config.json"


class StateConfig(BaseModel):
    version: int = 1
    crem_db: str | None = None
    chance_crem_db: str | None = None


def resolve_state_dir(
    state_dir: str | Path | None = None,
    *,
    cwd: str | Path | None = None,
) -> Path:
    return Path(
        state_dir
        or os.environ.get("MOLHANDS_STATE_DIR")
        or (Path(cwd) if cwd else Path.cwd()) / ".molhands"
    ).resolve()


def load_state_config(state_dir: Path) -> StateConfig:
    path = state_dir / CONFIG_FILENAME
    if not path.exists():
        return StateConfig()
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"could not read MolHands state config: {path}: {exc}") from exc
    return StateConfig.model_validate(payload)


def save_state_config(state_dir: Path, config: StateConfig) -> Path:
    state_dir.mkdir(parents=True, exist_ok=True)
    path = state_dir / CONFIG_FILENAME
    temporary = path.with_suffix(".json.tmp")
    temporary.write_text(
        config.model_dump_json(indent=2) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)
    return path


def configure_crem_database(
    state_dir: Path,
    database: str | Path,
    *,
    scope: Literal["general", "chance", "all"] = "all",
) -> StateConfig:
    config = load_state_config(state_dir)
    resolved = str(Path(database).expanduser().resolve())
    if scope in {"general", "all"}:
        config.crem_db = resolved
    if scope in {"chance", "all"}:
        config.chance_crem_db = resolved
    save_state_config(state_dir, config)
    return config


def resolve_crem_database(
    *,
    profile: str,
    state_dir: Path,
    explicit: str | Path | None = None,
) -> Path:
    if explicit:
        return Path(explicit).expanduser().resolve()

    if profile == "chance":
        chance_environment = os.environ.get("MOLHANDS_CHANCE_CREM_DB")
        if chance_environment:
            return Path(chance_environment).expanduser().resolve()

    common_environment = os.environ.get("MOLHANDS_CREM_DB")
    if common_environment:
        return Path(common_environment).expanduser().resolve()

    config = load_state_config(state_dir)
    if profile == "chance" and config.chance_crem_db:
        return Path(config.chance_crem_db).expanduser().resolve()
    if config.crem_db:
        return Path(config.crem_db).expanduser().resolve()
    return (state_dir / "crem_fragments.db").resolve()
