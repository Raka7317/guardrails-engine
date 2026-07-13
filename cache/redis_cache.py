"""
Redis-backed cache. Same interface as MemoryCache so it's a drop-in swap.
pip install redis
"""
import hashlib
import redis.asyncio as redis


class RedisCache:
    def __init__(self, url: str):
        self.client = redis.from_url(url, decode_responses=True)

    def _key(self, prompt: str) -> str:
        return f"guardrails:cache:{hashlib.sha256(prompt.encode()).hexdigest()}"

    async def get(self, prompt: str) -> str | None:
        return await self.client.get(self._key(prompt))

    async def set(self, prompt: str, value: str, ttl: int = 3600) -> None:
        await self.client.set(self._key(prompt), value, ex=ttl)
