from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel, Field


class Settings(BaseModel):
    model: str = Field(default="gpt-5.6-terra")
    knowledge_dir: Path = Field(default=Path("knowledge"))
    mcp_config: Path = Field(default=Path("mcp_servers.json"))

    @classmethod
    def from_env(cls) -> "Settings":
        load_dotenv()
        return cls(
            model=os.getenv("EMBEDPILOT_MODEL", "gpt-5.6-terra"),
            knowledge_dir=Path(os.getenv("EMBEDPILOT_KNOWLEDGE_DIR", "knowledge")),
            mcp_config=Path(os.getenv("EMBEDPILOT_MCP_CONFIG", "mcp_servers.json")),
        )
