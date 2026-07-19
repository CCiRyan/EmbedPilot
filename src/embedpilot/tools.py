from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .retrieval import DirectoryKnowledgeBase


TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "type": "function",
        "name": "search_automotive_knowledge",
        "description": "Search approved local engineering knowledge. Use citations in the final diagnosis.",
        "parameters": {
            "type": "object",
            "properties": {"query": {"type": "string"}, "limit": {"type": "integer", "minimum": 1, "maximum": 10}},
            "required": ["query"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "inspect_offline_trace",
        "description": "Read a local CAN/DLT/text trace. This is strictly offline and read-only.",
        "parameters": {
            "type": "object",
            "properties": {"path": {"type": "string"}},
            "required": ["path"],
            "additionalProperties": False,
        },
    },
]


class ReadOnlyTools:
    def __init__(self, knowledge_base: DirectoryKnowledgeBase) -> None:
        self.knowledge_base = knowledge_base

    def invoke(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        if name == "search_automotive_knowledge":
            hits = self.knowledge_base.search(arguments["query"], arguments.get("limit", 5))
            return {"hits": [hit.__dict__ for hit in hits]}
        if name == "inspect_offline_trace":
            path = Path(arguments["path"]).resolve()
            if not path.is_file():
                return {"error": "Trace file does not exist."}
            return {"path": str(path), "content": path.read_text(encoding="utf-8", errors="replace")[:20_000]}
        return {"error": f"Unknown or prohibited tool: {name}"}

    @staticmethod
    def parse_arguments(raw: str) -> dict[str, Any]:
        return json.loads(raw)
