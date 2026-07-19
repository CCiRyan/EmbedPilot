from __future__ import annotations

from typing import Any


class McpGateway:
    """Boundary for future MCP integration.

    Keep the agent unaware of a particular MCP client implementation. Production
    implementations must classify every tool as read-only, approval-required, or
    prohibited, and enforce that policy server-side as well.
    """

    def list_read_only_tools(self) -> list[dict[str, Any]]:
        return []

    def call(self, tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        raise PermissionError(f"MCP tool '{tool_name}' is not configured")
