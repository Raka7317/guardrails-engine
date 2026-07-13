"""
Base interface every guardrail module must implement.
Keeps the orchestrator completely decoupled from module internals.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Literal


@dataclass
class GuardrailResult:
    module: str
    risk_score: float          # 0.0 (safe) -> 1.0 (max risk)
    triggered: bool
    reason: str
    metadata: dict = field(default_factory=dict)
    latency_ms: float = 0.0


@dataclass
class RequestContext:
    prompt: str
    user_id: str = "anonymous"
    session_id: str = "default"
    source_docs: list[str] | None = None   # used later by hallucination/groundedness
    llm_response: str | None = None        # populated after the LLM call


class GuardrailModule(ABC):
    name: str
    cost_tier: Literal["cheap", "medium", "expensive"] = "medium"

    @abstractmethod
    async def check(self, context: RequestContext) -> GuardrailResult:
        ...
