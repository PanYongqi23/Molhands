from __future__ import annotations

import asyncio
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters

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
            "molhands_register_reference",
            "molhands_decompose_structure",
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

    asyncio.run(run_client())
