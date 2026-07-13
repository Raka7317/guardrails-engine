from core.base_module import GuardrailResult


class ConfidenceScorer:
    def score(self, output_results: list[GuardrailResult]) -> float:
        if not output_results:
            return 1.0
        avg_risk = sum(r.risk_score for r in output_results) / len(output_results)
        return round(1.0 - avg_risk, 3)
