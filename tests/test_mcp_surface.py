from __future__ import annotations

import asyncio
import importlib.util
import sys
from pathlib import Path

import pytest
from mcp import Client, StdioServerParameters
from mcp.server.mcpserver.exceptions import ToolError

from molhands import mcp_server


def test_mcp_server_is_importable_and_tools_exist() -> None:
    assert mcp_server.mcp is not None
    assert callable(mcp_server.molhands_fuse_fragments)
    assert callable(mcp_server.molhands_commit_batch)


def test_mcp_lists_and_calls_the_agent_tool_surface(
    monkeypatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setenv("MOLHANDS_STATE_DIR", str(tmp_path))
    monkeypatch.setenv("MOLHANDS_PROFILE", "general")
    mcp_server._editor = None
    try:
        tools = asyncio.run(mcp_server.mcp.list_tools())
        names = {tool.name for tool in tools}
        assert {
            "molhands_health",
            "molhands_list_fragment_templates",
            "molhands_register_reference",
            "molhands_register_template",
            "molhands_invert_atom_stereocenter",
            "molhands_set_atom_stereocenter",
            "molhands_clear_atom_stereocenter",
            "molhands_decompose_structure",
            "molhands_fuse_candidate_with_template",
            "molhands_search_fused_cores",
            "molhands_fuse_fragments",
            "molhands_commit_batch",
        }.issubset(names)
        assert all(name.startswith("molhands_") for name in names)

        result = asyncio.run(mcp_server.mcp.call_tool("molhands_health", {}))
        assert result.is_error is False
        assert result.structured_content is not None
        assert result.structured_content["ready"] is True
        assert result.structured_content["profile"] == "general"
    finally:
        mcp_server._editor = None


def test_mcp_stereocenter_round_trip(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("MOLHANDS_STATE_DIR", str(tmp_path))
    monkeypatch.setenv("MOLHANDS_PROFILE", "general")
    mcp_server._editor = None
    try:
        parent = asyncio.run(
            mcp_server.mcp.call_tool(
                "molhands_register_reference",
                {"smiles": "C[C@H](O)F", "label": "mcp:stereo"},
            )
        )
        candidate_id = parent.structured_content["candidate_id"]
        result = asyncio.run(
            mcp_server.mcp.call_tool(
                "molhands_invert_atom_stereocenter",
                {"candidate_id": candidate_id, "atom_index": 1},
            )
        )
        assert result.is_error is False
        assert result.structured_content is not None
        assert result.structured_content["canonical_smiles"] == "C[C@@H](O)F"
        assert result.structured_content["provenance"]["after_cip"] == "S"
    finally:
        mcp_server._editor = None


def test_mcp_tool_errors_keep_the_actionable_domain_message(
    monkeypatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setenv("MOLHANDS_STATE_DIR", str(tmp_path))
    monkeypatch.setenv("MOLHANDS_PROFILE", "general")
    mcp_server._editor = None
    try:
        with pytest.raises(ToolError) as exc_info:
            asyncio.run(
                mcp_server.mcp.call_tool(
                    "molhands_register_template",
                    {"template_id": "does-not-exist"},
                )
            )
        message = str(exc_info.value)
        assert "InvalidStructureError" in message
        assert "unknown fragment template" in message
    finally:
        mcp_server._editor = None


def test_mcp_stdio_server_completes_a_client_round_trip(tmp_path: Path) -> None:
    async def run_client() -> None:
        params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "molhands.mcp_server"],
            cwd=Path(__file__).resolve().parents[1],
            env={
                "MOLHANDS_PROFILE": "general",
                "MOLHANDS_STATE_DIR": str(tmp_path),
                "PYTHONIOENCODING": "utf-8",
            },
        )
        async with Client(params, read_timeout_seconds=15) as client:
            tools_result = await client.list_tools()
            assert any(tool.name == "molhands_health" for tool in tools_result.tools)

            result = await client.call_tool("molhands_health", {})
            assert result.is_error is False
            assert result.structured_content is not None
            assert result.structured_content["ready"] is True
            assert result.structured_content["profile"] == "general"

            templates = await client.call_tool(
                "molhands_list_fragment_templates",
                {"query": "benzene", "limit": 2},
            )
            assert templates.is_error is False
            assert templates.content
            assert "fusion_edges" in templates.content[0].text

            if importlib.util.find_spec("molcano") is not None:
                searched = await client.call_tool(
                    "molhands_search_fused_cores",
                    {
                        "seed_template_id": "benzene",
                        "template_ids": ["benzene", "thiophene"],
                        "min_rings": 2,
                        "max_rings": 2,
                        "max_results": 2,
                        "beam_width": 4,
                    },
                )
                assert searched.is_error is False
                assert searched.content
                assert "search_fused_cores" in searched.content[0].text

    asyncio.run(run_client())
