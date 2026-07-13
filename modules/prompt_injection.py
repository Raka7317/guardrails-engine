"""
pip install transformers torch
Uses a pretrained classifier - no fine-tuning needed for MVP.
"""
import asyncio

from core.base_module import GuardrailModule, GuardrailResult, RequestContext


class PromptInjectionDetector(GuardrailModule):
    name = "prompt_injection"
    cost_tier = "medium"

    def __init__(self):
        from transformers import pipeline
        self.classifier = pipeline(
            "text-classification",
            model="deepset/deberta-v3-base-injection",
        )

    async def check(self, context: RequestContext) -> GuardrailResult:
        result = await asyncio.to_thread(self.classifier, context.prompt[:512])
        result = result[0]
        is_injection = result["label"].upper() in ("INJECTION", "LABEL_1")
        score = result["score"] if is_injection else 1 - result["score"]

        return GuardrailResult(
            module=self.name,
            risk_score=float(score),
            triggered=score > 0.5,
            reason=result["label"],
            metadata=result,
        )
