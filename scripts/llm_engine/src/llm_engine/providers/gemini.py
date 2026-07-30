import os
from typing import AsyncGenerator, List
from .base import LLMProvider, Message, LLMResponse

class GeminiProvider(LLMProvider):
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY", "")

    async def generate(self, messages: List[Message], model: str, temperature: float = 0.0) -> LLMResponse:
        return LLMResponse(
            content="Mocked Gemini Response",
            prompt_tokens=10,
            completion_tokens=10,
            total_tokens=20,
            model=model
        )

    async def stream(self, messages: List[Message], model: str, temperature: float = 0.0) -> AsyncGenerator[str, None]:
        yield "Streaming mocked for Gemini"
