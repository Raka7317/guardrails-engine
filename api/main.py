"""
Entry point. Wires every module into the orchestrator exactly once, at startup.

TO ADD A NEW MODULE LATER:
  1. Write modules/your_module.py implementing GuardrailModule (see modules/pii_detector.py)
  2. Import it below
  3. Instantiate it in `lifespan()`
  4. Append it to INPUT_MODULES (pre-LLM) or OUTPUT_MODULES (post-LLM)
  5. Add its name + weight to core/config.py MODULE_WEIGHTS if it affects policy decisions
That's it - the orchestrator and policy engine require no other changes.
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from core.base_module import RequestContext
from core.orchestrator import Orchestrator
from core.config import settings

from modules.request_validator import RequestValidator
from modules.pii_detector import PIIDetector
from modules.prompt_injection import PromptInjectionDetector
from modules.jailbreak_detector import JailbreakDetector
from modules.toxicity_detector import ToxicityDetector
from modules.json_validator import JSONValidator
from modules.hallucination import HallucinationDetector
from modules.groundedness import GroundednessDetector

from llm.router import LLMRouter
from llm.gemini_client import GeminiProvider
from cache.memory_cache import MemoryCache

from observability.audit_logger import AuditLogger
from api.schemas import CheckRequest, CheckResponse

app_state: dict = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- Build input-stage modules (run in parallel, pre-LLM) ---
    input_modules = []
    if settings.ENABLE_PII:
        input_modules.append(PIIDetector())
    if settings.ENABLE_PROMPT_INJECTION:
        input_modules.append(PromptInjectionDetector())
    if settings.ENABLE_JAILBREAK:
        input_modules.append(JailbreakDetector())
    if settings.ENABLE_TOXICITY:
        input_modules.append(ToxicityDetector())

    # --- Build output-stage modules (run in parallel, post-LLM) ---
    output_modules = []
    if settings.ENABLE_JSON_VALIDATION:
        output_modules.append(JSONValidator())
    if settings.ENABLE_HALLUCINATION:
        output_modules.append(HallucinationDetector())
    if settings.ENABLE_GROUNDEDNESS:
        output_modules.append(GroundednessDetector())

    # --- LLM router (swap GeminiProvider for another provider here later) ---
    cache = MemoryCache()
    gemini = GeminiProvider(
        api_key=settings.GEMINI_API_KEY,
        model=settings.GEMINI_MODEL,
        cache=cache,
    )
    llm_router = LLMRouter(provider=gemini)

    app_state["orchestrator"] = Orchestrator(
        request_validator=RequestValidator(),
        input_modules=input_modules,
        llm_router=llm_router,
        output_modules=output_modules,
        logger=AuditLogger(),
    )

    yield
    app_state.clear()


app = FastAPI(title="Enterprise LLM Guardrails Engine", lifespan=lifespan)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/check", response_model=CheckResponse)
async def check(req: CheckRequest):
    orchestrator: Orchestrator = app_state["orchestrator"]
    context = RequestContext(
        prompt=req.prompt,
        user_id=req.user_id,
        session_id=req.session_id,
    )
    result = await orchestrator.process(context)
    return CheckResponse(**result)
