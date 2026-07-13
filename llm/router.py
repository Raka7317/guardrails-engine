from abc import ABC, abstractmethod
from core.base_module import RequestContext


class LLMProvider(ABC):
    @abstractmethod
    async def generate(self, prompt: str, **kwargs) -> str:
        ...


class LLMRouter:
    """
    Thin abstraction so the orchestrator never talks to Gemini directly.
    Swapping providers later = swap what's injected here, nothing else changes.
    """
    def __init__(self, provider: LLMProvider):
        self.provider = provider

    async def route(self, context: RequestContext) -> str:
        return await self.provider.generate(context.prompt)
