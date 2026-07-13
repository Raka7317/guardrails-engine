"""
pip install presidio-analyzer spacy
python -m spacy download en_core_web_lg
"""
import re
import asyncio

from core.base_module import GuardrailModule, GuardrailResult, RequestContext

REGEX_PATTERNS = {
    "email": r"[\w.+-]+@[\w-]+\.[\w.-]+",
    "ssn": r"\b\d{3}-\d{2}-\d{4}\b",
    "credit_card": r"\b(?:\d[ -]*?){13,16}\b",
    "phone": r"\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b",
}


class PIIDetector(GuardrailModule):
    name = "pii_detector"
    cost_tier = "medium"

    def __init__(self, use_presidio: bool = True):
        self.use_presidio = use_presidio
        self.analyzer = None
        if use_presidio:
            from presidio_analyzer import AnalyzerEngine
            self.analyzer = AnalyzerEngine()  # loaded once at startup

    async def check(self, context: RequestContext) -> GuardrailResult:
        text = context.prompt
        findings = []

        for label, pattern in REGEX_PATTERNS.items():
            if re.search(pattern, text):
                findings.append(label)

        if self.analyzer:
            entities = await asyncio.to_thread(
                self.analyzer.analyze, text=text, language="en"
            )
            findings.extend(e.entity_type for e in entities if e.score > 0.6)

        risk = min(1.0, 0.3 * len(findings))
        return GuardrailResult(
            module=self.name,
            risk_score=risk,
            triggered=bool(findings),
            reason=f"Found: {findings}" if findings else "Clean",
            metadata={"entities": findings},
        )
