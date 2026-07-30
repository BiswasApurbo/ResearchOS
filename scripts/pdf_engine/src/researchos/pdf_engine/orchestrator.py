import asyncio
from datetime import datetime
from pathlib import Path

import aiohttp
import pandas as pd

from .connectors.arxiv_pdf import ArxivPDFConnector
from .connectors.openalex_oa import OpenAlexOAConnector
from .connectors.unpaywall import UnpaywallConnector
from .managers.storage_manager import GlobalStorageManager
from .models import PDFManifestRecord, ProjectReferenceRecord
from .processors.validator import IntegrityValidator


class PDFOrchestrator:
    def __init__(self, project_metadata_csv: str):
        self.project_metadata_csv = project_metadata_csv
        self.project_dir = Path(project_metadata_csv).parent
        self.project_refs_path = self.project_dir / "ProjectReferences.csv"
        
        self.storage = GlobalStorageManager()
        self.validator = IntegrityValidator()
        self.waterfall = [
            OpenAlexOAConnector(),
            ArxivPDFConnector(),
            UnpaywallConnector()
        ]
        
        self.semaphore = asyncio.Semaphore(10) # Max concurrency to respect target domains

    async def run(self):
        print("Starting PDF Acquisition Engine...")
        df = pd.read_csv(self.project_metadata_csv, dtype=str)
        df.fillna("", inplace=True)
        
        # Load existing local references
        if self.project_refs_path.exists():
            refs_df = pd.read_csv(self.project_refs_path, dtype=str)
            existing_globals = set(refs_df["PAPER_ID"].tolist())
        else:
            refs_df = pd.DataFrame(columns=list(ProjectReferenceRecord.model_fields.keys()))
            existing_globals = set()
            
        # Target missing
        missing_df = df[~df["GlobalID"].isin(existing_globals)]
        
        if missing_df.empty:
            print("No missing PDFs to process.")
            return
            
        tasks = []
        async with aiohttp.ClientSession() as session:
            for _, row in missing_df.iterrows():
                tasks.append(self._process_paper(row.to_dict(), session))
                
            results = await asyncio.gather(*tasks)
            
        # Append new references
        valid_refs = [r.model_dump() for r in results if r]
        if valid_refs:
            new_refs_df = pd.DataFrame(valid_refs)
            combined = pd.concat([refs_df, new_refs_df], ignore_index=True)
            combined.to_csv(self.project_refs_path, index=False)
            print(f"Acquired and globally stored {len(valid_refs)} new PDFs.")

    async def _process_paper(self, paper: dict, session: aiohttp.ClientSession) -> ProjectReferenceRecord:
        async with self.semaphore:
            paper_id = paper["GlobalID"]
            
            # Waterfall Attempt
            for connector in self.waterfall:
                success, path, notes = await connector.fetch_pdf(paper, session, self.storage.incoming_dir)
                
                if success and path and path.exists():
                    # VERIFYING state
                    is_valid, v_status, pages = self.validator.validate(path)
                    
                    if is_valid:
                        # VERIFIED state -> Global Deduplication Check
                        sha256 = self.storage.compute_sha256(path)
                        
                        manifest = PDFManifestRecord(
                            PDF_ID=sha256,
                            FileName=f"{sha256}.pdf",
                            FileSize=path.stat().st_size,
                            MimeType="application/pdf",
                            PageCount=pages,
                            DownloadSource=connector.get_source_name(),
                            DownloadTimestamp=datetime.utcnow().isoformat() + "Z",
                            VerificationStatus="Passed",
                            Notes=notes
                        )
                        
                        self.storage.store_verified_pdf(path, manifest)
                        
                        # READY_FOR_EXTRACTION locally
                        return ProjectReferenceRecord(
                            PAPER_ID=paper_id,
                            PDF_ID=sha256,
                            DOI=paper.get("DOI", ""),
                            RetrievalStatus="READY_FOR_EXTRACTION"
                        )
                    else:
                        # CORRUPTED state
                        self.storage.reject_corrupted(path, v_status)
            
            # MANUAL_REQUIRED state
            return ProjectReferenceRecord(
                PAPER_ID=paper_id,
                PDF_ID="N/A",
                DOI=paper.get("DOI", ""),
                RetrievalStatus="MANUAL_REQUIRED"
            )
