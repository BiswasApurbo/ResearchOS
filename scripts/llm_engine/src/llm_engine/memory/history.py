from typing import List
from ..providers.base import Message

class ConversationMemory:
    def __init__(self, max_tokens: int = 4000):
        self.history: List[Message] = []
        self.max_tokens = max_tokens
        
    def add_message(self, role: str, content: str):
        self.history.append(Message(role=role, content=content))
        self._prune()
        
    def get_messages(self) -> List[Message]:
        return self.history
        
    def _prune(self):
        # Simplistic pruning strategy: keep last N messages
        if len(self.history) > 10:
            self.history = self.history[-10:]
