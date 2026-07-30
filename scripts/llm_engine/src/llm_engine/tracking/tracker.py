from .base import LLMResponse

class TokenTracker:
    def __init__(self):
        self.total_prompt_tokens = 0
        self.total_completion_tokens = 0
        self.total_cost = 0.0
        
    def record_usage(self, response: LLMResponse):
        self.total_prompt_tokens += response.prompt_tokens
        self.total_completion_tokens += response.completion_tokens
        self.total_cost += self._calculate_cost(response.model, response.prompt_tokens, response.completion_tokens)
        
    def _calculate_cost(self, model: str, prompt_tokens: int, completion_tokens: int) -> float:
        # Mock pricing table
        pricing = {
            "gpt-4-turbo": {"prompt": 0.01 / 1000, "completion": 0.03 / 1000},
            "claude-3-opus-20240229": {"prompt": 0.015 / 1000, "completion": 0.075 / 1000}
        }
        rates = pricing.get(model, {"prompt": 0.0, "completion": 0.0})
        return (prompt_tokens * rates["prompt"]) + (completion_tokens * rates["completion"])
        
    def get_summary(self):
        return {
            "prompt_tokens": self.total_prompt_tokens,
            "completion_tokens": self.total_completion_tokens,
            "total_tokens": self.total_prompt_tokens + self.total_completion_tokens,
            "estimated_cost_usd": round(self.total_cost, 4)
        }
