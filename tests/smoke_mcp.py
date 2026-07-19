"""Protocol smoke test for the local stdio log MCP server."""
from __future__ import annotations

import asyncio
import os
import tempfile
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main() -> None:
    with tempfile.TemporaryDirectory() as temp_dir:
        root = Path(temp_dir)
        (root / "ecu.log").write_text("line-1\nline-2\nline-3\n", encoding="utf-8")
        env = dict(os.environ, EMBEDPILOT_LOG_DIR=str(root))
        params = StdioServerParameters(
            command=os.sys.executable,
            args=["-m", "embedpilot.log_mcp_server"],
            env=env,
        )
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                tools = await session.list_tools()
                assert {tool.name for tool in tools.tools} >= {"list_logs", "read_log"}
                result = await session.call_tool("read_log", {"relative_path": "ecu.log", "tail_lines": 2})
                assert not result.isError
                print(result.model_dump_json(indent=2))
                assert result.structuredContent is not None
                assert result.structuredContent["content"] == "line-2\nline-3"
    print("MCP smoke test passed")


if __name__ == "__main__":
    asyncio.run(main())
