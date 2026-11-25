"""Minimal administrative CLI. Agents should use the MCP server."""

from __future__ import annotations

import argparse
import json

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
    if args.command == "serve":
        import os

        os.environ["MOLHANDS_MCP_TRANSPORT"] = args.transport
        from .mcp_server import main as run_mcp

        run_mcp()
        return

    editor = MolHands(
        profile=args.profile,
        state_dir=args.state_dir,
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
