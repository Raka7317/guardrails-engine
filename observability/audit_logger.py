import json
import logging
import time

logger = logging.getLogger("guardrails.audit")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
handler.setFormatter(logging.Formatter("%(message)s"))
logger.addHandler(handler)


class AuditLogger:
    def log(self, context, input_results, output_results, payload: dict):
        record = {
            "timestamp": time.time(),
            "user_id": context.user_id,
            "session_id": context.session_id,
            "prompt_length": len(context.prompt),
            "rejected": payload.get("rejected"),
            "reason": payload.get("reason"),
            "confidence": payload.get("confidence"),
            "total_latency_ms": payload.get("total_latency_ms"),
            "input_checks": [
                {"module": r.module, "risk_score": r.risk_score, "triggered": r.triggered,
                 "latency_ms": r.latency_ms}
                for r in input_results
            ],
            "output_checks": [
                {"module": r.module, "risk_score": r.risk_score, "triggered": r.triggered,
                 "latency_ms": r.latency_ms}
                for r in output_results
            ],
        }
        logger.info(json.dumps(record))
