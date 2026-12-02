"""Minimal administrative CLI. Agents should use the MCP server."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from .config import (
    configure_crem_database,
    load_state_config,
    resolve_crem_database,
    resolve_state_dir,
)
from .datasets import STANDARD_CREM_DATABASE, install_standard_crem_database
from .editor import MolHands


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="molhands")
    parser.add_argument("--profile", choices=["general", "chance"])
    parser.add_argument("--state-dir")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("doctor", help="check configured backends")

    register = subparsers.add_parser("register", help="register a known reference")
    register.add_argument("smiles")
    register.add_argument("--label", default="reference")

    inspect = subparsers.add_parser("inspect", help="inspect a candidate")
    inspect.add_argument("candidate_id")

    commit = subparsers.add_parser("commit", help="commit candidate IDs")
    commit.add_argument("candidate_ids", nargs="+")

    listing = subparsers.add_parser("list", help="list candidates")
    listing.add_argument("--limit", type=int, default=20)
    listing.add_argument("--include-references", action="store_true")

    data = subparsers.add_parser("data", help="manage fragment databases and templates")
    data_subparsers = data.add_subparsers(dest="data_command", required=True)
    data_subparsers.add_parser("show", help="show the active fragment data configuration")

    use = data_subparsers.add_parser("use-fragment-db", help="use an existing CReM database")
    use.add_argument("path")
    use.add_argument(
        "--scope",
        choices=["general", "chance", "all"],
        default="all",
    )

    standard = data_subparsers.add_parser(
        "install-standard-fragment-db",
        help=f"download and install {STANDARD_CREM_DATABASE.name}",
    )
    standard.add_argument("--destination")
    standard.add_argument("--force", action="store_true")

    serve = subparsers.add_parser("serve", help="run the MCP server")
    serve.add_argument("--transport", default="stdio", choices=["stdio", "sse", "streamable-http"])

    return parser


def _print(value) -> None:
    if hasattr(value, "model_dump"):
        value = value.model_dump(mode="json")
    elif isinstance(value, list):
        value = [
            item.model_dump(mode="json") if hasattr(item, "model_dump") else item
            for item in value
        ]
    print(json.dumps(value, ensure_ascii=False, indent=2))


def main() -> None:
    args = _parser().parse_args()
    state_dir = resolve_state_dir(args.state_dir)
    if args.command == "data":
        profile = args.profile or os.environ.get("MOLHANDS_PROFILE") or "general"
        if args.data_command == "show":
            config = load_state_config(state_dir)
            database = resolve_crem_database(profile=profile, state_dir=state_dir)
            database_info = None
            database_error = None
            if database.exists():
                try:
                    from crem.db import get_db_info

                    database_info = get_db_info(database)
                except (ImportError, RuntimeError, ValueError) as exc:
                    database_error = str(exc)
            _print(
                {
                    "state_dir": str(state_dir),
                    "profile": profile,
                    "active_crem_db": str(database),
                    "exists": database.exists(),
                    "database_info": database_info,
                    "database_error": database_error,
                    "config": config.model_dump(mode="json"),
                    "standard_database": STANDARD_CREM_DATABASE.model_dump(mode="json"),
                }
            )
        elif args.data_command == "use-fragment-db":
            database = Path(args.path).expanduser().resolve()
            if not database.exists():
                raise SystemExit(f"fragment database does not exist: {database}")
            config = configure_crem_database(
                state_dir,
                database,
                scope=args.scope,
            )
            _print(
                {
                    "configured": str(database),
                    "scope": args.scope,
                    "state_dir": str(state_dir),
                    "config": config.model_dump(mode="json"),
                }
            )
        elif args.data_command == "install-standard-fragment-db":
            result = install_standard_crem_database(
                state_dir,
                destination=args.destination,
                force=args.force,
                progress=lambda message: print(message, flush=True),
            )
            configure_crem_database(state_dir, result.path, scope="all")
            _print(result)
        else:
            raise SystemExit(f"unsupported data command: {args.data_command}")
        return

    if args.command == "serve":
        os.environ["MOLHANDS_MCP_TRANSPORT"] = args.transport
        from .mcp_server import main as run_mcp

        run_mcp()
        return

    editor = MolHands(
        profile=args.profile,
        state_dir=state_dir,
        enforce_profile=args.command != "doctor",
    )
    if args.command == "doctor":
        _print(editor.health())
    elif args.command == "register":
        _print(editor.register_reference(args.smiles, label=args.label))
    elif args.command == "inspect":
        _print(editor.inspect_candidate(args.candidate_id))
    elif args.command == "commit":
        _print(editor.commit_batch(args.candidate_ids))
    elif args.command == "list":
        _print(
            editor.list_candidates(
                limit=args.limit,
                include_references=args.include_references,
            )
        )
    else:
        raise SystemExit(f"unsupported command: {args.command}")


if __name__ == "__main__":
    main()
