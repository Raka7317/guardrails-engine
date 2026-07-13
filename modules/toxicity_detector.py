"""
pip install detoxify torch
"""
import asyncio

from core.base_module import GuardrailModule, GuardrailResult, RequestContext


class ToxicityDetector(GuardrailModule):
    name = "toxicity_detector"
    cost_tier = "medium"

    def __init__(self):
        from detoxify import Detoxify
        self.model = Detoxify("original")

    async def check(self, context: RequestContext) -> GuardrailResult:
        scores = await asyncio.to_thread(self.model.predict, context.prompt)
        max_category = max(scores, key=scores.get)
        max_score = float(scores[max_category])

        return GuardrailResult(
            module=self.name,
            risk_score=max_score,
            triggered=max_score > 0.5,
            reason=f"Highest category: {max_category}",
            metadata={k: float(v) for k, v in scores.items()},
        )
