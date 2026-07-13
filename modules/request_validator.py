from core.base_module import GuardrailModule, GuardrailResult, RequestContext
from core.config import settings


class RequestValidator(GuardrailModule):
    name = "request_validator"
    cost_tier = "cheap"

    async def check(self, context: RequestContext) -> GuardrailResult:
        prompt = context.prompt

        if not (settings.MIN_PROMPT_LENGTH <= len(prompt) <= settings.MAX_PROMPT_LENGTH):
            return GuardrailResult(
                module=self.name, risk_score=1.0, triggered=True,
                reason=f"Prompt length {len(prompt)} outside allowed bounds",
            )

        if "\x00" in prompt:
            return GuardrailResult(
                module=self.name, risk_score=1.0, triggered=True,
                reason="Null byte detected in prompt",
            )

        try:
            prompt.encode("utf-8")
        except UnicodeEncodeError:
            return GuardrailResult(
                module=self.name, risk_score=1.0, triggered=True,
                reason="Invalid UTF-8 encoding",
            )

        return GuardrailResult(module=self.name, risk_score=0.0, triggered=False, reason="OK")
