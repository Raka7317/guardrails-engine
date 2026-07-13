import os
from dotenv import load_dotenv

# Automatically loads variables from a .env file in the project root into
# os.environ, if one exists. Works the same on Windows/Mac/Linux - no need
# to manually `export` or set $env: vars in the shell.
load_dotenv()


class Settings:
    # --- Gemini ---
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

    # --- Request validator ---
    MAX_PROMPT_LENGTH: int = 8000
    MIN_PROMPT_LENGTH: int = 1

    # --- Policy engine weights (tune as you gather real traffic data) ---
    MODULE_WEIGHTS: dict[str, float] = {
        "pii_detector": 0.9,
        "prompt_injection": 0.7,
        "jailbreak_detector": 0.8,
        "toxicity_detector": 0.6,
    }
    HARD_BLOCK_THRESHOLD: float = 0.9   # any single module above this = instant reject
    AGGREGATE_BLOCK_THRESHOLD: float = 0.75

    # --- Feature flags: turn modules on/off without touching code ---
    ENABLE_PII: bool = True
    ENABLE_PROMPT_INJECTION: bool = True
    ENABLE_JAILBREAK: bool = True
    ENABLE_TOXICITY: bool = True
    ENABLE_JSON_VALIDATION: bool = True
    ENABLE_HALLUCINATION: bool = False   # Phase 2 - needs source_docs
    ENABLE_GROUNDEDNESS: bool = False    # Phase 2 - needs source_docs

    # --- Caching ---
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    CACHE_TTL_SECONDS: int = 3600


settings = Settings()
