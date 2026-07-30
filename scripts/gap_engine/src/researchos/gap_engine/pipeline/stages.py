import json
import uuid
from collections import defaultdict

import pyarrow.parquet as pq
from researchos.gap_engine.gap.models import (
    FutureWorkRecord,
    GapRecord,
    Provenance,
    TrendRecord,
)
from researchos.gap_engine.gap.schema import GapType, TrendType
from researchos.gap_engine.pipeline.context import GapContext
from researchos.gap_engine.pipeline.interfaces import GapPipelineStage
from researchos.gap_engine.storage.manager import GapStorageManager


class LoadContextStage(GapPipelineStage):
    def run(self, context: GapContext) -> GapContext:
        # Load Evidence
        for path in context.EvidenceParquetPaths:
            if path.exists():
                table = pq.read_table(str(path))
                raw_ev = table.to_pylist()
                context.RawEvidence.extend(raw_ev)
                
        # Build Evidence Map
        for ev in context.RawEvidence:
            context.EvidenceMap[ev["ObjectID"]] = ev
            
        # Load Entities
        if context.EntityParquetPath.exists():
            table = pq.read_table(str(context.EntityParquetPath))
            context.RawEntities = table.to_pylist()
            
        # Load Graph Edges
        if context.GraphEdgesPath.exists():
            table = pq.read_table(str(context.GraphEdgesPath))
            context.RawGraphEdges = table.to_pylist()
            for d in context.RawGraphEdges:
                if isinstance(d.get("EvidenceIDs"), str):
                    try:
                        d["EvidenceIDs"] = json.loads(d["EvidenceIDs"])
                    except:
                        pass
                        
        # Load Taxonomy Nodes
        if context.TaxonomyNodesPath.exists():
            table = pq.read_table(str(context.TaxonomyNodesPath))
            context.RawTaxonomyNodes = table.to_pylist()
            
        return context

class TemporalTrendStage(GapPipelineStage):
    def run(self, context: GapContext) -> GapContext:
        # Count frequency of each CanonicalEntityID
        entity_freq = defaultdict(int)
        
        for edge in context.RawGraphEdges:
            if edge["EdgeType"] in {"MENTIONS", "SUPPORTS", "EVALUATES"}:
                ent_id = edge["TargetNode"]
                for ev_id in edge.get("EvidenceIDs", []):
                    entity_freq[ent_id] += 1
                    
        # Identify trends (Naive frequency threshold for now)
        for ent_id, freq in entity_freq.items():
            if freq > 5:
                trend_type = TrendType.EMERGING
            else:
                continue
                
            prov = Provenance(PDF_ID="N/A", EvidenceID="N/A", EntityID=ent_id)
            
            trend = TrendRecord(
                TrendID=str(uuid.uuid4()),
                CanonicalEntityID=ent_id,
                TrendType=trend_type,
                FrequencyCount=freq,
                GrowthRate=1.0,  # placeholder
                Timestamps=[],
                ProvenanceList=[prov]
            )
            context.Trends.append(trend)
            
        return context

class TopologyGapStage(GapPipelineStage):
    def run(self, context: GapContext) -> GapContext:
        # Find Taxonomy Nodes with no supporting entities (Sparse regions)
        for node in context.RawTaxonomyNodes:
            supporting = node.get("SupportingEntityIDs")
            if isinstance(supporting, str):
                try:
                    supporting = json.loads(supporting)
                except:
                    supporting = []
            elif not supporting:
                supporting = []
                
            if len(supporting) == 0:
                prov = Provenance(PDF_ID="N/A", EvidenceID="N/A", EntityID="N/A", TaxonomyNode=node.get("TaxonomyID"))
                
                gap = GapRecord(
                    GapID=str(uuid.uuid4()),
                    CanonicalEntityID="N/A",
                    GapType=GapType.TAXONOMY_HOLE,
                    Description=f"Taxonomy node '{node.get('Name')}' has no entities.",
                    RelatedEntities=[],
                    ProvenanceList=[prov]
                )
                context.Gaps.append(gap)
                
        return context

class FutureWorkExtractionStage(GapPipelineStage):
    def run(self, context: GapContext) -> GapContext:
        future_phrases = ["future work", "remains open", "further research", "open question"]
        
        for ev in context.RawEvidence:
            text = str(ev.get("EvidenceText", "")).lower()
            if any(p in text for p in future_phrases):
                ev_id = ev.get("ObjectID", "")
                prov = Provenance(PDF_ID=ev.get("PDF_ID", ""), EvidenceID=ev_id, EntityID="N/A")
                
                fw = FutureWorkRecord(
                    FutureWorkID=str(uuid.uuid4()),
                    CanonicalEntityID="N/A",
                    Description=text,
                    ProvenanceList=[prov]
                )
                context.FutureWorks.append(fw)
                
        context.Metrics["TotalTrends"] = len(context.Trends)
        context.Metrics["TotalGaps"] = len(context.Gaps)
        context.Metrics["TotalOpportunities"] = len(context.Opportunities)
        context.Metrics["TotalFutureWorks"] = len(context.FutureWorks)
        
        return context

class StorageStage(GapPipelineStage):
    def __init__(self, base_dir: str):
        self.base_dir = base_dir
        
    def run(self, context: GapContext) -> GapContext:
        sm = GapStorageManager(self.base_dir)
        sm.save(context.Trends, context.Gaps, context.Opportunities, context.FutureWorks, context.Metrics)
        return context
