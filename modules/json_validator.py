"""
pip install jsonschema
"""
import json
from jsonschema import validate, ValidationError

from core.base_module import GuardrailModule, GuardrailResult, RequestContext


class JSONValidator(GuardrailModule):
    name = "json_validator"
    cost_tier = "cheap"

    def __init__(self, schema: dict | None = None):
        self.schema = schema  # None = only check it's valid JSON, no schema enforcement

    async def check(self, context: RequestContext) -> GuardrailResult:
        response = context.llm_response or ""
        try:
            parsed = json.loads(response)
            if self.schema:
                validate(instance=parsed, schema=self.schema)
            return GuardrailResult(module=self.name, risk_score=0.0, triggered=False, reason="Valid JSON")
        except (json.JSONDecodeError, ValidationError) as e:
            return GuardrailResult(
                module=self.name, risk_score=1.0, triggered=True, reason=str(e)
            )
