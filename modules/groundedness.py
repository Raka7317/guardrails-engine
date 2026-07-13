"""
Phase 2 module. Same dependency as hallucination.py - needs context.source_docs.
"""
from core.base_module import GuardrailModule, GuardrailResult, RequestContext


class GroundednessDetector(GuardrailModule):
    name = "groundedness_detector"
    cost_tier = "expensive"

    async def check(self, context: RequestContext) -> GuardrailResult:
        if not context.source_docs:
            return GuardrailResult(
                module=self.name, risk_score=0.0, triggered=False,
                reason="No source_docs provided - check skipped",
            )
        # Phase 2 TODO: score how well llm_response is grounded in source_docs.
        return GuardrailResult(module=self.name, risk_score=0.0, triggered=False, reason="Not implemented")
