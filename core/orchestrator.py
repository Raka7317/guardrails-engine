import asyncio
import time

from core.base_module import GuardrailModule, GuardrailResult, RequestContext
from core.policy_engine import PolicyEngine, Decision
from core.confidence_scorer import ConfidenceScorer


class Orchestrator:
    def __init__(
        self,
        request_validator: GuardrailModule,
        input_modules: list[GuardrailModule],
        llm_router,                       # llm.router.LLMRouter
        output_modules: list[GuardrailModule],
        logger=None,
        policy_engine: PolicyEngine | None = None,
        confidence_scorer: ConfidenceScorer | None = None,
    ):
        self.request_validator = request_validator
        self.input_modules = input_modules
        self.llm_router = llm_router
        self.output_modules = output_modules
        self.logger = logger
        self.policy_engine = policy_engine or PolicyEngine()
        self.confidence_scorer = confidence_scorer or ConfidenceScorer()

    async def process(self, context: RequestContext) -> dict:
        start = time.perf_counter()

        # Stage 0: request validator (hard gate, runs first, synchronously)
        rv_result = await self._timed(self.request_validator, context)
        if rv_result.triggered:
            return self._finish(context, [rv_result], [], rejected=True,
                                 reason=rv_result.reason, start=start)

        # Stage 1: parallel input checks
        input_results = await asyncio.gather(
            *[self._timed(m, context) for m in self.input_modules]
        )
        decision, meta = self.policy_engine.decide(list(input_results))
        if decision == Decision.REJECT:
            return self._finish(context, list(input_results), [], rejected=True,
                                 reason=meta.get("reason"), start=start)

        # Stage 2: LLM call (via router -> current provider is Gemini)
        context.llm_response = await self.llm_router.route(context)

        # Stage 3: parallel output checks
        output_results = await asyncio.gather(
            *[self._timed(m, context) for m in self.output_modules]
        ) if self.output_modules else []

        confidence = self.confidence_scorer.score(list(output_results))
        return self._finish(context, list(input_results), list(output_results),
                             rejected=False, confidence=confidence, start=start)

    async def _timed(self, module: GuardrailModule, context: RequestContext) -> GuardrailResult:
        t0 = time.perf_counter()
        result = await module.check(context)
        result.latency_ms = round((time.perf_counter() - t0) * 1000, 2)
        return result

    def _finish(self, context, input_results, output_results, rejected,
                reason=None, confidence=1.0, start=None):
        total_latency = round((time.perf_counter() - start) * 1000, 2) if start else None
        payload = {
            "response": None if rejected else context.llm_response,
            "rejected": rejected,
            "reason": reason,
            "confidence": None if rejected else confidence,
            "checks": [r.__dict__ for r in input_results + output_results],
            "total_latency_ms": total_latency,
        }
        if self.logger:
            self.logger.log(context, input_results, output_results, payload)
        return payload
