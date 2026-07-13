"""
Simple in-memory TTL cache for the MVP.
Swap for cache/redis_cache.py (same interface) once you need multi-instance caching.
"""
import time
import hashlib


class MemoryCache:
    def __init__(self):
        self._store: dict[str, tuple[str, float]] = {}

    def _key(self, prompt: str) -> str:
        return hashlib.sha256(prompt.encode()).hexdigest()

    async def get(self, prompt: str) -> str | None:
        key = self._key(prompt)
        entry = self._store.get(key)
        if not entry:
            return None
        value, expires_at = entry
        if time.time() > expires_at:
            del self._store[key]
            return None
        return value

    async def set(self, prompt: str, value: str, ttl: int = 3600) -> None:
        key = self._key(prompt)
        self._store[key] = (value, time.time() + ttl)
