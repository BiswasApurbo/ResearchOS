from typing import List, Dict, Any

class ContextBuilder:
    def __init__(self, max_tokens: int = 4000):
        self.max_tokens = max_tokens

    def build_context(self, retrieved_chunks: List[Dict[str, Any]]) -> str:
        unique_chunks = {}
        for chunk in retrieved_chunks:
            if chunk["chunk_id"] not in unique_chunks:
                unique_chunks[chunk["chunk_id"]] = chunk
                
        # Simple token estimation: 1 word ~= 1.3 tokens
        current_tokens = 0
        context_parts = []
        
        for idx, chunk in enumerate(unique_chunks.values()):
            text = chunk["text"]
            estimated_tokens = len(text.split()) * 1.3
            
            if current_tokens + estimated_tokens > self.max_tokens:
                break
                
            citation = f"[Citation: {chunk['document_id']}]"
            context_parts.append(f"Document {idx + 1} {citation}:\n{text}")
            current_tokens += estimated_tokens
            
        return "\n\n".join(context_parts)

class PromptBuilder:
    @staticmethod
    def build_prompt(system_prompt: str, context: str, user_query: str) -> List[Dict[str, str]]:
        # Strictly separate system instructions, retrieved context, and user query
        # to prevent prompt injection attacks where user input overwrites system behavior.
        
        safe_context = f"=== START RETRIEVED CONTEXT ===\n{context}\n=== END RETRIEVED CONTEXT ==="
        
        return [
            {"role": "system", "content": system_prompt},
            {"role": "system", "content": safe_context},
            {"role": "user", "content": user_query}
        ]
