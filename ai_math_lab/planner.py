"""Planner interfaces. The MVP performs no online API calls."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from .problem import Problem


@dataclass(frozen=True)
class PlanArtifact:
    source: str
    status: str
    content: str


class BasePlanner(ABC):
    @abstractmethod
    def plan(self, problem: Problem) -> PlanArtifact:
        """Return an unverified candidate planning artifact."""


class MockPlanner(BasePlanner):
    """Default deterministic planner requiring no network or API key."""

    def plan(self, problem: Problem) -> PlanArtifact:
        return PlanArtifact(
            source="mock",
            status="candidate",
            content=(
                f"Restate the claim over {problem.domain}; inspect small cases; "
                "look for an algebraic invariant; formalize selected steps in Lean."
            ),
        )


class ChatPromptPlanner(BasePlanner):
    """Manual-chat planner represented by a generated prompt."""

    def plan(self, problem: Problem) -> PlanArtifact:
        from .chat_prompt import render_chat_prompt

        return PlanArtifact("manual-chat-prompt", "candidate", render_chat_prompt(problem))


class ManualChatPlanner(ChatPromptPlanner):
    """Backward-readable name for the manual chat workflow."""


class FutureApiPlanner(BasePlanner):
    """Explicit placeholder for future opt-in provider integrations."""

    def plan(self, problem: Problem) -> PlanArtifact:
        raise NotImplementedError(
            "API planning is not implemented in this MVP; no API key is required."
        )
