"""Read-only local log server exposed through the Model Context Protocol (MCP)."""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

server = FastMCP("EmbedPilot Log Reader", json_response=True)
_ALLOWED_SUFFIXES = {".log", ".txt", ".dlt", ".asc"}
_MAX_BYTES = 1_000_000


def _log_root() -> Path:
    """Return the configured root and create no directories as a side effect."""
    return Path(os.getenv("EMBEDPILOT_LOG_DIR", "logs")).resolve()


def _safe_log_path(relative_path: str) -> Path:
    """Accept only a relative log path located under EMBEDPILOT_LOG_DIR."""
    candidate = Path(relative_path)
    if candidate.is_absolute():
        raise ValueError("Use a path relative to EMBEDPILOT_LOG_DIR.")
    root = _log_root()
    resolved = (root / candidate).resolve()
    if root != resolved and root not in resolved.parents:
        raise ValueError("Path escapes the configured log directory.")
    if resolved.suffix.lower() not in _ALLOWED_SUFFIXES:
        raise ValueError(f"Unsupported log extension: {resolved.suffix or '(none)'}")
    if not resolved.is_file():
        raise FileNotFoundError(f"Log file not found: {relative_path}")
    return resolved


@server.tool()
def list_logs() -> list[dict[str, Any]]:
    """List permitted log files, relative to the configured log directory."""
    root = _log_root()
    if not root.is_dir():
        return []
    return [
        {"path": str(path.relative_to(root)), "size_bytes": path.stat().st_size}
        for path in sorted(root.rglob("*"))
        if path.is_file() and path.suffix.lower() in _ALLOWED_SUFFIXES
    ]


@server.tool()
def read_log(relative_path: str, tail_lines: int = 500) -> dict[str, Any]:
    """Read the final lines of a permitted local log. It never writes or follows paths outside the log directory."""
    if not 1 <= tail_lines <= 5_000:
        raise ValueError("tail_lines must be between 1 and 5000.")
    path = _safe_log_path(relative_path)
    if path.stat().st_size > _MAX_BYTES:
        raise ValueError(f"Log exceeds the {_MAX_BYTES}-byte read limit; export a smaller slice first.")
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    return {
        "path": relative_path,
        "total_lines": len(lines),
        "returned_lines": min(len(lines), tail_lines),
        "content": "\n".join(lines[-tail_lines:]),
    }


def main() -> None:
    server.run(transport="stdio")


if __name__ == "__main__":
    main()
