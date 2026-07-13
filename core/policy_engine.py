from enum import Enum

from core.base_module import GuardrailResult
from core.config import settings


class Decision(Enum):
    REJECT = "reject"
    CONTINUE = "continue"


class PolicyEngine:
    def decide(self, results: list[GuardrailResult]) -> tuple[Decision, dict]:
        # Hard rule: any single module firing above threshold = instant reject
        for r in results:
            if r.risk_score >= settings.HARD_BLOCK_THRESHOLD:
                return Decision.REJECT, {
                    "reason": f"{r.module} hard block ({r.risk_score:.2f})",
                    "score": r.risk_score,
                }

        weights = settings.MODULE_WEIGHTS
        total_weight = sum(weights.get(r.module, 0.5) for r in results) or 1.0
        weighted = sum(r.risk_score * weights.get(r.module, 0.5) for r in results)
        normalized = weighted / total_weight

        if normalized >= settings.AGGREGATE_BLOCK_THRESHOLD:
            return Decision.REJECT, {"reason": "aggregate score exceeded", "score": normalized}

        return Decision.CONTINUE, {"score": normalized}
