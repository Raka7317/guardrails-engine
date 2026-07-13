from pydantic import BaseModel, Field


class CheckRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=8000)
    user_id: str = "anonymous"
    session_id: str = "default"


class CheckResponse(BaseModel):
    response: str | None
    rejected: bool
    reason: str | None = None
    confidence: float | None = None
    checks: list[dict]
    total_latency_ms: float | None = None
