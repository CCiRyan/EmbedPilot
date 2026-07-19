from __future__ import annotations

import json

from openai import OpenAI

from .config import Settings
from .retrieval import DirectoryKnowledgeBase
from .tools import TOOL_DEFINITIONS, ReadOnlyTools

SYSTEM_PROMPT = """You are EmbedPilot, a safety-first automotive embedded software debugging assistant.
Focus on AUTOSAR BSW/MCAL, diagnostics, network stacks, ECU startup, and offline logs.
Use available knowledge tools before claiming a project-specific fact. Distinguish evidence,
hypotheses, and validation steps. Cite retrieved sources. Never claim you executed a vehicle
or ECU action. Never propose flashing, actuator control, DTC clearing, routine control, or
any safety/security-sensitive action as an automated step; mark it as approval-required.
Return: observed evidence, ranked hypotheses, safe verification steps, and escalation risks.
"""


class DebugAgent:
    def __init__(self, settings: Settings) -> None:
        self.client = OpenAI()
        self.settings = settings
        self.tools = ReadOnlyTools(DirectoryKnowledgeBase(settings.knowledge_dir))

    def investigate(self, question: str) -> str:
        response = self.client.responses.create(
            model=self.settings.model,
            instructions=SYSTEM_PROMPT,
            input=question,
            tools=TOOL_DEFINITIONS,
        )
        while True:
            calls = [item for item in response.output if item.type == "function_call"]
            if not calls:
                return response.output_text
            outputs = []
            for call in calls:
                try:
                    result = self.tools.invoke(call.name, self.tools.parse_arguments(call.arguments))
                except Exception as error:  # Tool failures are evidence, not silent fallbacks.
                    result = {"error": str(error)}
                outputs.append({"type": "function_call_output", "call_id": call.call_id, "output": json.dumps(result)})
            response = self.client.responses.create(
                model=self.settings.model,
                previous_response_id=response.id,
                input=outputs,
                tools=TOOL_DEFINITIONS,
            )
