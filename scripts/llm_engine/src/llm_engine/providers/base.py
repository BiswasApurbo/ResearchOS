from abc import ABC, abstractmethod
from typing import AsyncGenerator, Dict, List, Any, Optional
from pydantic import BaseModel

class Message(BaseModel):
    role: str # 'system', 'user', 'assistant'
    content: str

class LLMResponse(BaseModel):
    content: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    model: str

class LLMProvider(ABC):
    """Abstract interface for all LLM providers."""
    
    @abstractmethod
    async def generate(self, messages: List[Message], model: str, temperature: float = 0.0) -> LLMResponse:
        """Synchronous (from client perspective) generation."""
        pass
        
    @abstractmethod
    async def stream(self, messages: List[Message], model: str, temperature: float = 0.0) -> AsyncGenerator[str, None]:
        """Streaming generation returning token chunks."""
        pass
