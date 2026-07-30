import json
import uuid
from collections import defaultdict

import pyarrow.parquet as pq
from researchos.contradiction_engine.contradiction.models import (
    AgreementRecord,
    ConflictCluster,
    ConflictRecord,
    Provenance,
)
from researchos.contradiction_engine.contradiction.schema import ConflictType, Polarity
from researchos.contradiction_engine.pipeline.context import ContradictionContext
from researchos.contradiction_engine.pipeline.interfaces import (
    ContradictionPipelineStage,
)
from researchos.contradiction_engine.storage.manager import ContradictionStorageManager


class LoadContextStage(ContradictionPipelineStage):
    def run(self, context: ContradictionContext) -> ContradictionContext:
        # Load Evidence
        for path in context.EvidenceParquetPaths:
            if path.exists():
                table = pq.read_table(str(path))
                raw_ev = table.to_pylist()
                for d in raw_ev:
                    for k, v in d.items():
                        if isinstance(v, str) and (v.startswith('{') or v.startswith('[')):
                            try:
                                d[k] = json.loads(v)
                            except json.JSONDecodeError:
                                pass
                context.RawEvidence.extend(raw_ev)
                
        # Build Evidence Map
        for ev in context.RawEvidence:
            context.EvidenceMap[ev["ObjectID"]] = ev
            
        # Load Entities
        if context.EntityParquetPath.exists():
            table = pq.read_table(str(context.EntityParquetPath))
            context.RawEntities = table.to_pylist()
            
        # Load Graph Edges (to find which evidence maps to which entities)
        if context.GraphEdgesPath.exists():
            table = pq.read_table(str(context.GraphEdgesPath))
            context.RawGraphEdges = table.to_pylist()
            for d in context.RawGraphEdges:
                if isinstance(d.get("EvidenceIDs"), str):
                    try:
                        d["EvidenceIDs"] = json.loads(d["EvidenceIDs"])
                    except:
                        pass
                        
        return context

class PolarityDetectionStage(ContradictionPipelineStage):
    def _create_provenance(self, evidence: dict) -> Provenance:
        return Provenance(
            EvidenceID=evidence.get("ObjectID", ""),
            SentenceID=evidence.get("SourceObjectID", ""),
            ParagraphID=evidence.get("ParentID", ""),
            SectionID=evidence.get("SectionName", ""),
            PDF_ID=evidence.get("PDF_ID", "")
        )
        
    def _detect_polarity(self, ev1_text: str, ev2_text: str) -> Polarity:
        # Extremely naive deterministic polarity detection
        negation_words = {"not", "fails", "cannot", "contradicts", "disagrees", "opposite", "never", "however", "although"}
        
        # Count negations in both
        ev1_neg = sum(1 for w in ev1_text.lower().split() if w in negation_words)
        ev2_neg = sum(1 for w in ev2_text.lower().split() if w in negation_words)
        
        # If one has odd negations and other has even (or zero), they MIGHT contradict
        if (ev1_neg % 2) != (ev2_neg % 2):
            return Polarity.CONTRADICTION
        return Polarity.AGREEMENT
        
    def run(self, context: ContradictionContext) -> ContradictionContext:
        # Group evidence by canonical entity
        # EdgeSource = CanonicalEntity, EdgeTarget = ?, EvidenceIDs = [...]
        entity_evidence_map = defaultdict(list)
        
        for edge in context.RawGraphEdges:
            if edge["EdgeType"] in {"MENTIONS", "SUPPORTS", "EVALUATES"}:
                ent_id = edge["TargetNode"]
                # some edges point to CanonicalEntities
                for ev_id in edge.get("EvidenceIDs", []):
                    if ev_id in context.EvidenceMap:
                        entity_evidence_map[ent_id].append(context.EvidenceMap[ev_id])
                        
        # Now detect contradictions
        for ent_id, evidence_list in entity_evidence_map.items():
            if len(evidence_list) < 2:
                continue
                
            # Compare all pairs (naive O(N^2) for benchmark)
            for i in range(len(evidence_list)):
                for j in range(i + 1, len(evidence_list)):
                    ev1 = evidence_list[i]
                    ev2 = evidence_list[j]
                    
                    # Prevent self-comparisons from same paper
                    if ev1.get("PDF_ID") == ev2.get("PDF_ID"):
                        continue
                        
                    ev1_text = ev1.get("EvidenceText", "")
                    ev2_text = ev2.get("EvidenceText", "")
                    
                    polarity = self._detect_polarity(ev1_text, ev2_text)
                    
                    prov1 = self._create_provenance(ev1)
                    prov2 = self._create_provenance(ev2)
                    
                    if polarity == Polarity.CONTRADICTION:
                        record = ConflictRecord(
                            ConflictID=str(uuid.uuid4()),
                            CanonicalEntityID=ent_id,
                            Polarity=polarity,
                            ConflictType=ConflictType.SEMANTIC,
                            LeftProvenance=prov1,
                            RightProvenance=prov2,
                            LeftClaim=ev1_text,
                            RightClaim=ev2_text
                        )
                        context.Contradictions.append(record)
                    else:
                        record = AgreementRecord(
                            AgreementID=str(uuid.uuid4()),
                            CanonicalEntityID=ent_id,
                            Polarity=polarity,
                            LeftProvenance=prov1,
                            RightProvenance=prov2,
                            LeftClaim=ev1_text,
                            RightClaim=ev2_text
                        )
                        context.Agreements.append(record)
                        
        return context

class ClusterFormationStage(ContradictionPipelineStage):
    def run(self, context: ContradictionContext) -> ContradictionContext:
        # Group records by CanonicalEntityID
        cluster_map = defaultdict(lambda: {"agreements": 0, "contradictions": 0, "records": []})
        
        for c in context.Contradictions:
            cluster_map[c.CanonicalEntityID]["contradictions"] += 1
            cluster_map[c.CanonicalEntityID]["records"].append(c.ConflictID)
            
        for a in context.Agreements:
            cluster_map[a.CanonicalEntityID]["agreements"] += 1
            
        for ent_id, data in cluster_map.items():
            dom = Polarity.AGREEMENT
            if data["contradictions"] > data["agreements"]:
                dom = Polarity.CONTRADICTION
                
            cluster = ConflictCluster(
                ClusterID=str(uuid.uuid4()),
                CanonicalEntityID=ent_id,
                ConflictRecords=data["records"],
                DominantPolarity=dom,
                TotalAgreements=data["agreements"],
                TotalContradictions=data["contradictions"]
            )
            context.Clusters.append(cluster)
            
        context.Metrics["TotalContradictions"] = len(context.Contradictions)
        context.Metrics["TotalAgreements"] = len(context.Agreements)
        context.Metrics["TotalClusters"] = len(context.Clusters)
        return context

class StorageStage(ContradictionPipelineStage):
    def __init__(self, base_dir: str):
        self.base_dir = base_dir
        
    def run(self, context: ContradictionContext) -> ContradictionContext:
        sm = ContradictionStorageManager(self.base_dir)
        sm.save(context.Contradictions, context.Agreements, context.Clusters, context.Metrics)
        return context
