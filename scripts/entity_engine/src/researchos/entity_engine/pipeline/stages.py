import json
import re
import uuid
from typing import Any

import editdistance
import pyarrow.parquet as pq
from researchos.entity_engine.objects.alias import AliasLedgerRecord
from researchos.entity_engine.objects.canonical_entity import CanonicalEntity
from researchos.entity_engine.objects.enums import EntityType
from researchos.entity_engine.objects.review_queue import EntityReviewRecord
from researchos.entity_engine.pipeline.context import ResolutionContext
from researchos.entity_engine.pipeline.interfaces import PipelineStage

# Basic type mapping from EvidenceType to EntityType (where applicable)
TYPE_MAP = {
    "Method": EntityType.METHOD,
    "Architecture": EntityType.ARCHITECTURE,
    "Dataset": EntityType.DATASET,
    "Benchmark": EntityType.BENCHMARK,
    "Metric": EntityType.METRIC,
    "Algorithm": EntityType.ALGORITHM,
    "Threat Model": EntityType.THREAT_MODEL
}

class LoadEvidenceStage(PipelineStage):
    def run(self, context: ResolutionContext) -> ResolutionContext:
        evidence = []
        for pdf_id in context.PDF_IDs:
            try:
                parquet_path = context.WorkingDirectory / pdf_id / "Evidence.parquet"
                if not parquet_path.exists():
                    continue
                table = pq.read_table(str(parquet_path))
                df = table.to_pandas()
                for _, row in df.iterrows():
                    d = row.to_dict()
                    if isinstance(d.get("Metadata"), str):
                        try:
                            d["Metadata"] = json.loads(d["Metadata"])
                        except Exception:
                            d["Metadata"] = {}
                    evidence.append(d)
            except Exception as e:
                context.Errors.append(f"Failed to load Evidence for {pdf_id}: {e!s}")
                
        context.InputEvidence = evidence
        context.Metrics["loaded_evidence_count"] = len(evidence)
        return context

class NormalizationStage(PipelineStage):
    def normalize_text(self, text: str) -> str:
        # Case normalization
        t = text.lower()
        # Unicode/Punctuation removal (keep alphanumerics and spaces)
        t = re.sub(r'[^a-z0-9\s]', ' ', t)
        # Whitespace normalization
        t = re.sub(r'\s+', ' ', t).strip()
        # Common plural normalization (very basic trailing 's' removal if > 3 chars)
        if len(t) > 3 and t.endswith('s') and not t.endswith('ss'):
            t = t[:-1]
        return t

    def run(self, context: ResolutionContext) -> ResolutionContext:
        normalized = []
        for ev in context.InputEvidence:
            text = ev.get("EvidenceText", "")
            if not text or len(text) > 100:  # Skip long paragraphs, entities are usually short
                continue
            
            # Map evidence type to entity type, skip if not an entity type
            ev_type = ev.get("EvidenceType")
            if ev_type not in TYPE_MAP:
                # Some are not directly mapped, but might be treated as METHOD by default if needed
                continue
                
            norm_text = self.normalize_text(text)
            if not norm_text:
                continue
                
            ev["_normalized_text"] = norm_text
            ev["_entity_type"] = TYPE_MAP[ev_type]
            normalized.append(ev)
            
        context.NormalizedEntities = normalized
        context.Metrics["normalized_entity_count"] = len(normalized)
        return context

class AliasResolutionStage(PipelineStage):
    def __init__(self, exact_only: bool = False, max_distance: int = 2):
        self.exact_only = exact_only
        self.max_distance = max_distance

    def run(self, context: ResolutionContext) -> ResolutionContext:
        # Group strictly by normalized text first
        exact_groups: dict[str, list[dict[str, Any]]] = {}
        for ev in context.NormalizedEntities:
            ntext = ev["_normalized_text"]
            exact_groups.setdefault(ntext, []).append(ev)
            
        clusters = {}
        processed = set()
        
        unique_names = list(exact_groups.keys())
        
        # Blocking strategy:
        # 1. Bucket by First Character
        # 2. Bucket by Token Count
        buckets: dict[str, list[str]] = {}
        for name in unique_names:
            if not name:
                continue
            first_char = name[0] if len(name) > 0 else "_"
            token_count = len(name.split())
            bucket_key = f"{first_char}_{token_count}"
            buckets.setdefault(bucket_key, []).append(name)
            
        for bucket_key, bucket_names in buckets.items():
            for i, name_a in enumerate(bucket_names):
                if name_a in processed:
                    continue
                
                cluster = list(exact_groups[name_a])
                processed.add(name_a)
                
                if not self.exact_only:
                    for j in range(i + 1, len(bucket_names)):
                        name_b = bucket_names[j]
                        if name_b in processed:
                            continue
                            
                        dist = editdistance.eval(name_a, name_b)
                        
                        # If very close, group them to the same cluster. 
                        # If edit distance is 1 or 2, we will merge but tag for review.
                        if dist <= self.max_distance:
                            # Tag everything in the B group with a review flag and distance
                            for item in exact_groups[name_b]:
                                item["_review_flag"] = True
                                item["_review_dist"] = dist
                                item["_candidate_b_text"] = name_b
                                item["_candidate_a_text"] = name_a
                            cluster.extend(exact_groups[name_b])
                            processed.add(name_b)
                
                # The canonical name for the cluster is the most frequent raw text
                raw_counts = {}
                for item in cluster:
                    raw = item["EvidenceText"]
                    raw_counts[raw] = raw_counts.get(raw, 0) + 1
                canonical_raw = max(raw_counts.items(), key=lambda x: x[1])[0]
                
                clusters[canonical_raw] = cluster
            
        context.AliasClusters = clusters
        context.Metrics["alias_clusters_count"] = len(clusters)
        return context

class CanonicalEntityStage(PipelineStage):
    def run(self, context: ResolutionContext) -> ResolutionContext:
        canonical_entities = []
        alias_ledger = []
        review_queue = []
        
        for canonical_name, cluster in context.AliasClusters.items():
            entity_id = str(uuid.uuid4())
            aliases = set()
            source_evidence_ids = []
            pdfs = set()
            
            entity_type = cluster[0]["_entity_type"]
            
            for item in cluster:
                raw_text = item["EvidenceText"]
                aliases.add(raw_text)
                source_evidence_ids.append(item["ObjectID"])
                pdfs.add(item["PDF_ID"])
                
                # Check if it needs review (distance > 0)
                if item.get("_review_flag"):
                    review_record = EntityReviewRecord(
                        ObjectID=str(uuid.uuid4()),
                        PDF_ID=item["PDF_ID"],
                        PageNumber=item.get("PageNumber", 1),
                        Confidence=0.5,
                        ParserVersion=context.EngineVersion,
                        CandidateA_ID=entity_id,
                        CandidateB_ID=item["ObjectID"], # Abusing for source ID
                        CandidateA_Text=item.get("_candidate_a_text", ""),
                        CandidateB_Text=item.get("_candidate_b_text", ""),
                        SimilarityScore=1.0 / (1.0 + item.get("_review_dist", 1)),
                        Reason=f"Edit distance {item.get('_review_dist')} merge"
                    )
                    review_queue.append(review_record)
                
                # Create Alias Ledger Record
                alias_record = AliasLedgerRecord(
                    ObjectID=str(uuid.uuid4()),
                    PDF_ID=item["PDF_ID"],
                    PageNumber=item.get("PageNumber", 1),
                    Confidence=item.get("Confidence", 1.0),
                    ParserVersion=context.EngineVersion,
                    CanonicalEntityID=entity_id,
                    AliasText=raw_text,
                    SourceEvidenceID=item["ObjectID"],
                    SentenceID=item.get("ParentID")
                )
                alias_ledger.append(alias_record)
            
            pdf_list = list(pdfs)
            canonical = CanonicalEntity(
                ObjectID=entity_id,
                PDF_ID=pdf_list[0] if pdf_list else "unknown",
                PageNumber=1,
                Confidence=1.0,
                ParserVersion=context.EngineVersion,
                CanonicalName=canonical_name,
                EntityType=entity_type,
                Aliases=list(aliases),
                FirstSeenPDF=pdf_list[0] if pdf_list else "unknown",
                LastSeenPDF=pdf_list[-1] if pdf_list else "unknown",
                OccurrenceCount=len(cluster),
                SourceEvidenceIDs=source_evidence_ids
            )
            canonical_entities.append(canonical)
            
        context.CanonicalEntities = canonical_entities
        context.AliasLedger = alias_ledger
        context.ReviewQueue = review_queue
        
        context.Metrics["canonical_entities_count"] = len(canonical_entities)
        context.Metrics["alias_ledger_count"] = len(alias_ledger)
        context.Metrics["review_queue_count"] = len(review_queue)
        
        return context

class ValidatorStage(PipelineStage):
    def run(self, context: ResolutionContext) -> ResolutionContext:
        failures = 0
        valid_canonical = []
        valid_aliases = []
        
        # Provenance rules: Canonical -> Aliases -> SourceEvidence
        valid_evidence_ids = {ev["ObjectID"] for ev in context.InputEvidence}
        
        for alias in context.AliasLedger:
            if alias.SourceEvidenceID not in valid_evidence_ids:
                failures += 1
            else:
                valid_aliases.append(alias)
                
        # Validate that CanonicalEntities have valid source evidence
        for entity in context.CanonicalEntities:
            valid_src = [s for s in entity.SourceEvidenceIDs if s in valid_evidence_ids]
            if not valid_src:
                failures += 1
            else:
                entity.SourceEvidenceIDs = valid_src
                valid_canonical.append(entity)
                
        context.CanonicalEntities = valid_canonical
        context.AliasLedger = valid_aliases
        context.Metrics["validation_failures"] = failures
        
        if failures > 0:
            context.Errors.append(f"Validation failed for {failures} entities/aliases due to orphan checks.")
            
        return context
