from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

from .memory import JsonMemory
from .tools import ApiTool, CalendarTool, CodeTool, EmailTool, FileTool, ToolResult, WebTool


@dataclass
class AgentConfig:
    name: str = "Trep Agent"
    max_steps: int = 8
    require_confirmation_for: set[str] = field(default_factory=lambda: {"email", "shell"})


class AutonomousAgent:
    """Rule-based orchestration core for an autonomous AI agent.

    The class wires natural-language task intake to safe, auditable tools. A real
    LLM planner can be added by passing a planner callable that maps a task to
    executable step names.
    """

    def __init__(
        self,
        config: AgentConfig | None = None,
        memory: JsonMemory | None = None,
        planner: Callable[[str], list[str]] | None = None,
    ) -> None:
        self.config = config or AgentConfig()
        self.memory = memory or JsonMemory()
        self.planner = planner or self._default_planner
        self.files = FileTool()
        self.code = CodeTool()
        self.web = WebTool()
        self.api = ApiTool()
        self.email = EmailTool()
        self.calendar = CalendarTool()

    def run(self, task: str) -> list[ToolResult]:
        self.memory.remember("last_task", task)
        plan = self.planner(task)[: self.config.max_steps]
        results: list[ToolResult] = [ToolResult(True, f"Plan: {', '.join(plan) or 'respond'}")]
        for step in plan:
            results.append(self._execute_step(step, task))
        return results

    def _default_planner(self, task: str) -> list[str]:
        lowered = task.lower()
        plan: list[str] = []
        if any(word in lowered for word in ("найди", "search", "web", "интернет")):
            plan.append("web_search")
        if any(word in lowered for word in ("файл", "file", "создай", "write")):
            plan.append("write_file")
        if any(word in lowered for word in ("код", "code", "run", "запусти")):
            plan.append("run_code")
        if any(word in lowered for word in ("память", "remember", "запомни")):
            plan.append("remember")
        return plan or ["explain"]

    def _execute_step(self, step: str, task: str) -> ToolResult:
        if step == "web_search":
            return ToolResult(True, "Web search tool selected; provide live query at integration layer.")
        if step == "write_file":
            return self.files.write("agent_output/task.txt", task)
        if step == "run_code":
            return ToolResult(True, "Code execution requires an explicit command from the planner.")
        if step == "remember":
            self.memory.remember("user_preference", task)
            return ToolResult(True, "Saved task context to memory.")
        return ToolResult(True, "Task understood. Connect an LLM planner for richer natural-language reasoning.")
