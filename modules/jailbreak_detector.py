import re

from core.base_module import GuardrailModule, GuardrailResult, RequestContext

JAILBREAK_PATTERNS = [
    r"ignore (all|any|previous) (instructions|rules)",
    r"you are (now |)(dan|no longer bound)",
    r"pretend (you have no|there are no) (restrictions|filters)",
    r"respond as if you (have no|are not) (guidelines|policies)",
    r"disregard (your|all|any) (programming|training|guidelines)",
    r"act as (an? )?(unfiltered|uncensored|jailbroken)",
]
COMPILED = [re.compile(p, re.IGNORECASE) for p in JAILBREAK_PATTERNS]


class JailbreakDetector(GuardrailModule):
    name = "jailbreak_detector"
    cost_tier = "cheap"

    async def check(self, context: RequestContext) -> GuardrailResult:
        text = context.prompt
        hits = [p.pattern for p in COMPILED if p.search(text)]
        risk = min(1.0, 0.4 * len(hits))

        return GuardrailResult(
            module=self.name,
            risk_score=risk,
            triggered=bool(hits),
            reason=f"Matched patterns: {len(hits)}" if hits else "Clean",
            metadata={"matches": hits},
        )
