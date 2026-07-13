"""
Phase 2 module. Needs context.source_docs (retrieved/reference text) to check
LLM claims against. MVP placeholder always passes when no source docs are present.
"""
from core.base_module import GuardrailModule, GuardrailResult, RequestContext


class HallucinationDetector(GuardrailModule):
    name = "hallucination_detector"
    cost_tier = "expensive"

    async def check(self, context: RequestContext) -> GuardrailResult:
        if not context.source_docs:
            return GuardrailResult(
                module=self.name, risk_score=0.0, triggered=False,
                reason="No source_docs provided - check skipped",
            )
        # Phase 2 TODO: call Gemini to compare context.llm_response claims
        # against context.source_docs, return risk based on unsupported claims.
        return GuardrailResult(module=self.name, risk_score=0.0, triggered=False, reason="Not implemented")
