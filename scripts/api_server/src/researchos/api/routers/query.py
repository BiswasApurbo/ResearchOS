from fastapi import APIRouter, Depends
from researchos.api.dependencies import get_current_user, require_project_member
from researchos.api.database.models import User
from researchos.api.schemas.requests import QueryRequest

from researchos.api.rag.retrieval import RetrievalEngine
from researchos.api.rag.context import ContextBuilder, PromptBuilder
from researchos.api.llm.provider import LLMService

router = APIRouter(prefix="/projects/{project_id}/query", tags=["Query Engine"])

retrieval_engine = RetrievalEngine()
context_builder = ContextBuilder()
llm_service = LLMService()

@router.post("/")
async def query_knowledge_base(
    project_id: int,
    request: QueryRequest, 
    current_user: User = Depends(get_current_user),
    membership = Depends(require_project_member)
):
    # 1. Retrieval
    results = await retrieval_engine.search(project_id=project_id, query=request.query)
    
    # 2. Context Builder
    context = context_builder.build_context(results)
    
    # 3. Prompt Builder
    system_prompt = "You are ResearchOS, an AI research assistant. Answer the user's query based ONLY on the provided context."
    messages = PromptBuilder.build_prompt(system_prompt, context, request.query)
    
    # 4. LLM Response
    answer = await llm_service.generate_response(messages)
    
    # 5. Citations mapping
    citations = [{"document_id": r["document_id"], "score": r["score"]} for r in results]
    
    return {
        "query": request.query,
        "answer": answer,
        "citations": citations
    }

@router.get("/gaps")
async def get_research_gaps(current_user: User = Depends(get_current_user)):
    return {"message": "Gaps endpoint stub", "gaps": []}

@router.get("/contradictions")
async def get_contradictions(current_user: User = Depends(get_current_user)):
    return {"message": "Contradictions endpoint stub", "contradictions": []}

@router.get("/entities")
async def get_entities(current_user: User = Depends(get_current_user)):
    return {"message": "Entities endpoint stub", "entities": []}

@router.get("/evidence")
async def get_evidence(current_user: User = Depends(get_current_user)):
    return {"message": "Evidence endpoint stub", "evidence": []}
