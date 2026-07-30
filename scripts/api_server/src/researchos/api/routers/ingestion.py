from fastapi import APIRouter, Depends
from researchos.api.dependencies import get_current_user
from researchos.api.database.models import User
from researchos.api.schemas.requests import SearchRequest, ImportRequest, PdfImportRequest

router = APIRouter(prefix="/papers", tags=["Ingestion & Search"])

@router.post("/search")
async def search_papers(request: SearchRequest, current_user: User = Depends(get_current_user)):
    return {"message": "Search stub", "results": []}

@router.post("/import")
async def import_papers(request: ImportRequest, current_user: User = Depends(get_current_user)):
    return {"message": "Import stub", "imported_ids": request.paper_ids}

@router.post("/pdfs/import")
async def import_pdfs(request: PdfImportRequest, current_user: User = Depends(get_current_user)):
    return {"message": "PDF import stub", "queued_urls": request.pdf_urls}
