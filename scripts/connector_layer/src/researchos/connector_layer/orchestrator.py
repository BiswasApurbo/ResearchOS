import asyncio
import time
import uuid
from datetime import datetime

import aiohttp

from .adapters.arxiv_adapter import ArxivAdapter
from .adapters.crossref_adapter import CrossrefAdapter
from .adapters.openalex_adapter import OpenAlexAdapter
from .adapters.semanticscholar_adapter import SemanticScholarAdapter
from .connectors.arxiv import ArxivConnector
from .connectors.crossref import CrossrefConnector
from .connectors.openalex import OpenAlexConnector
from .connectors.semanticscholar import SemanticScholarConnector
from .logger import ReportGenerator, get_logger
from .models import SearchContext, UnifiedPaperRecord
from .processors.dashboard import DashboardGenerator
from .processors.deduplicator import Deduplicator
from .processors.normalizer import Normalizer
from .processors.validator import Validator
from .writers.csv_writer import CSVWriter
from .writers.manifest_writer import ManifestWriter

logger = get_logger("Orchestrator")

class Orchestrator:
    def __init__(self, output_path: str):
        self.output_path = output_path
        self.connectors = [
            OpenAlexConnector(),
            CrossrefConnector(),
            SemanticScholarConnector(),
            ArxivConnector()
        ]
        self.adapters = {
            "OpenAlex": OpenAlexAdapter(),
            "Crossref": CrossrefAdapter(),
            "SemanticScholar": SemanticScholarAdapter(),
            "arXiv": ArxivAdapter()
        }
        self.normalizer = Normalizer()
        self.validator = Validator()
        self.deduplicator = Deduplicator()
        self.csv_writer = CSVWriter()
        self.manifest = ManifestWriter()
        self.dashboard = DashboardGenerator()
        self.reporter = ReportGenerator()
        
    async def run(self, query: str):
        start_time = time.time()
        session_id = f"SRCH-{uuid.uuid4().hex[:8].upper()}"
        context = SearchContext(query=query)
        logger.info(f"Initiating Session {session_id} for query: '{query}'")
        
        health_report = {}
        new_records: list[UnifiedPaperRecord] = []
        
        timestamp = f"{datetime.utcnow().isoformat()}Z"
        
        # 1. Fetch & Adapt
        async with aiohttp.ClientSession() as session:
            tasks = [c.fetch(context, session) for c in self.connectors]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for connector, result in zip(self.connectors, results):
                source_name = connector.get_source_name()
                if isinstance(result, Exception):
                    logger.error(f"Connector {source_name} failed: {result}")
                    health_report[source_name] = {"status": "FAIL", "error": str(result), "hits": 0}
                else:
                    _, raw_payloads = result
                    adapter = self.adapters[source_name]
                    adapted_records = adapter.parse(raw_payloads, timestamp)
                    new_records.extend(adapted_records)
                    health_report[source_name] = {"status": "OK", "hits": len(adapted_records)}
                    
        raw_hits = len(new_records)
        
        # 2. Pipeline
        normalized = self.normalizer.sanitize(new_records)
        valid_records, failed_records = self.validator.validate(normalized)
        
        # 3. Global Idempotency Merge
        historical_df = self.csv_writer.read_historical_df(self.output_path)
        deduplicated_df = self.deduplicator.process_with_history(valid_records, historical_df)
        
        # 4. Atomic Write
        self.csv_writer.write_df(deduplicated_df, self.output_path)
        
        elapsed = time.time() - start_time
        
        accepted_hits = len(deduplicated_df) - len(historical_df) if not deduplicated_df.empty else 0
        
        # 5. Manifest & Logging
        metrics = {
            "query": query,
            "execution_time_seconds": elapsed,
            "raw_hits": raw_hits,
            "validation_failures": len(failed_records),
            "accepted_hits": accepted_hits,
            "output_path": self.output_path,
            "health_report": health_report
        }
        
        self.manifest.write_manifest(session_id, context, metrics)
        self.reporter.write_health_report(health_report)
        self.reporter.write_execution_metrics(metrics)
        self.reporter.write_execution_report_md(metrics, health_report)
        self.dashboard.generate(deduplicated_df)
        
        logger.info(f"Pipeline complete in {elapsed:.2f}s. {len(deduplicated_df)} total unique papers on disk.")
