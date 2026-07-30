import aiohttp
import json
import os
from typing import AsyncGenerator, List
from .base import LLMProvider, Message, LLMResponse

class AnthropicProvider(LLMProvider):
    def __init__(self):
        self.api_key = os.getenv("ANTHROPIC_API_KEY", "")
        self.base_url = "https://api.anthropic.com/v1/messages"

    async def generate(self, messages: List[Message], model: str, temperature: float = 0.0) -> LLMResponse:
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json"
        }
        
        # Anthropic extracts system prompt to a separate field
        system_msgs = [m.content for m in messages if m.role == 'system']
        system_prompt = system_msgs[0] if system_msgs else ""
        anthropic_msgs = [m.model_dump() for m in messages if m.role != 'system']

        payload = {
            "model": model,
            "max_tokens": 4096,
            "system": system_prompt,
            "messages": anthropic_msgs,
            "temperature": temperature
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(self.base_url, headers=headers, json=payload) as response:
                response.raise_for_status()
                data = await response.json()
                
                return LLMResponse(
                    content=data["content"][0]["text"],
                    prompt_tokens=data["usage"]["input_tokens"],
                    completion_tokens=data["usage"]["output_tokens"],
                    total_tokens=data["usage"]["input_tokens"] + data["usage"]["output_tokens"],
                    model=model
                )

    async def stream(self, messages: List[Message], model: str, temperature: float = 0.0) -> AsyncGenerator[str, None]:
        # Simplified stream stub for Anthropic
        yield "Streaming not fully implemented in mock yet."
