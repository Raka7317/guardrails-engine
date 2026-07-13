"""
pip install google-genai tenacity
"""
from google import genai
from tenacity import retry, stop_after_attempt, wait_exponential

from llm.router import LLMProvider


class GeminiProvider(LLMProvider):
    def __init__(self, api_key: str, model: str = "gemini-2.0-flash", cache=None):
        self.client = genai.Client(api_key=api_key)
        self.model = model
        self.cache = cache  # any object with async get(prompt)/set(prompt, value, ttl)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(min=1, max=10),
        reraise=True,
    )
    async def generate(self, prompt: str, **kwargs) -> str:
        if self.cache:
            cached = await self.cache.get(prompt)
            if cached is not None:
                return cached

        response = await self.client.aio.models.generate_content(
            model=self.model,
            contents=prompt,
        )
        text = response.text or ""

        if self.cache:
            await self.cache.set(prompt, text)

        return text