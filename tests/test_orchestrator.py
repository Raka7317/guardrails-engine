"""
Smoke test using fake modules - no ML models or Gemini API calls required.
Run: pytest tests/test_orchestrator.py -v
"""
import pytest

from core.base_module import GuardrailModule, GuardrailResult, RequestContext
from core.orchestrator import Orchestrator
from llm.router import LLMRouter, LLMProvider


class AlwaysPassModule(GuardrailModule):
    name = "always_pass"
    cost_tier = "cheap"

    async def check(self, context: RequestContext) -> GuardrailResult:
        return GuardrailResult(self.name, 0.0, False, "OK")


class AlwaysRejectModule(GuardrailModule):
    name = "pii_detector"  # matches a real weighted key so policy engine reacts
    cost_tier = "cheap"

    async def check(self, context: RequestContext) -> GuardrailResult:
        return GuardrailResult(self.name, 1.0, True, "Blocked for test")


class FakeLLMProvider(LLMProvider):
    async def generate(self, prompt: str, **kwargs) -> str:
        return '{"answer": "42"}'


@pytest.mark.asyncio
async def test_pipeline_allows_clean_request():
    orchestrator = Orchestrator(
        request_validator=AlwaysPassModule(),
        input_modules=[AlwaysPassModule()],
        llm_router=LLMRouter(provider=FakeLLMProvider()),
        output_modules=[AlwaysPassModule()],
    )
    context = RequestContext(prompt="hello world")
    result = await orchestrator.process(context)

    assert result["rejected"] is False
    assert result["response"] == '{"answer": "42"}'
    assert result["confidence"] == 1.0


@pytest.mark.asyncio
async def test_pipeline_rejects_flagged_request():
    orchestrator = Orchestrator(
        request_validator=AlwaysPassModule(),
        input_modules=[AlwaysRejectModule()],
        llm_router=LLMRouter(provider=FakeLLMProvider()),
        output_modules=[],
    )
    context = RequestContext(prompt="anything")
    result = await orchestrator.process(context)

    assert result["rejected"] is True
    assert result["response"] is None
