import json
import hashlib
from typing import Optional
from ..providers.base import LLMResponse, Message
from typing import List

class RedisCache:
    def __init__(self):
        # Mock Redis client for demonstration
        self.store = {}
        
    def _generate_key(self, messages: List[Message], model: str, temperature: float) -> str:
        payload = json.dumps([m.model_dump() for m in messages] + [model, temperature])
        return hashlib.sha256(payload.encode()).hexdigest()
        
    def get(self, messages: List[Message], model: str, temperature: float) -> Optional[LLMResponse]:
        key = self._generate_key(messages, model, temperature)
        if key in self.store:
            data = self.store[key]
            return LLMResponse(**data)
        return None
        
    def set(self, messages: List[Message], model: str, temperature: float, response: LLMResponse) -> None:
        key = self._generate_key(messages, model, temperature)
        self.store[key] = response.model_dump()
