from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

class SearchRequest(BaseModel):
    query: str = Field(..., description="Query string for ArXiv/SemanticScholar")
    max_results: int = 10

class ImportRequest(BaseModel):
    paper_ids: List[str] = Field(..., description="List of canonical PaperIDs (e.g. arXiv ID)")

class PdfImportRequest(BaseModel):
    pdf_urls: List[str] = Field(..., description="URLs to raw PDFs to ingest")

class QueryRequest(BaseModel):
    query: str = Field(..., description="Natural language query string")
    filters: Optional[Dict[str, Any]] = None

class SynthesisRequest(BaseModel):
    topic: str = Field(..., description="Topic to synthesize into a literature review")
    include_citations: bool = True
