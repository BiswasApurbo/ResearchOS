import json
import uuid

import pyarrow.parquet as pq
from researchos.graph_engine.graph.edge import GraphEdge
from researchos.graph_engine.graph.node import GraphNode
from researchos.graph_engine.graph.schema import EdgeType, NodeType
from researchos.graph_engine.pipeline.context import GraphContext
from researchos.graph_engine.pipeline.interfaces import GraphPipelineStage
from researchos.graph_engine.queries.statistics import GraphStatistics
from researchos.graph_engine.storage.manager import GraphStorageManager
from researchos.graph_engine.validation.validator import GraphValidator


class LoadEntitiesStage(GraphPipelineStage):
    def run(self, context: GraphContext) -> GraphContext:
        if context.EntityParquetPath.exists():
            table = pq.read_table(str(context.EntityParquetPath))
            context.RawEntities = table.to_pylist()
            # Parse nested JSON
            for d in context.RawEntities:
                for k, v in d.items():
                    if isinstance(v, str) and (v.startswith('[') or v.startswith('{')):
                        try:
                            d[k] = json.loads(v)
                        except json.JSONDecodeError:
                            pass
        return context

class LoadEvidenceStage(GraphPipelineStage):
    def run(self, context: GraphContext) -> GraphContext:
        all_evidence = []
        for path in context.EvidenceParquetPaths:
            if path.exists():
                table = pq.read_table(str(path))
                raw_ev = table.to_pylist()
                all_evidence.extend(raw_ev)
                
        context.RawEvidence = all_evidence
        for d in context.RawEvidence:
            for k, v in d.items():
                if isinstance(v, str) and (v.startswith('[') or v.startswith('{')):
                    try:
                        d[k] = json.loads(v)
                    except json.JSONDecodeError:
                        pass
        return context

class NodeBuilderStage(GraphPipelineStage):
    def run(self, context: GraphContext) -> GraphContext:
        graph = context.Graph
        
        # 1. Build CanonicalEntity Nodes
        for ent in context.RawEntities:
            node_id = ent.get("ObjectID")
            if not node_id:
                continue
            # Build attributes
            attrs = {k: v for k, v in ent.items() if k not in ["ObjectID"]}
            
            node = GraphNode(
                NodeID=node_id,
                NodeType=NodeType.CANONICAL_ENTITY,
                Version=ent.get("ParserVersion", 1),
                SourceIDs=ent.get("SourceEvidenceIDs", []),
                Confidence=1.0,
                Attributes=attrs
            )
            graph.add_node(node)
            
        # 2. Build Evidence Nodes & Paper Nodes (Simple extraction)
        papers_seen = set()
        for ev in context.RawEvidence:
            node_id = ev.get("ObjectID")
            if not node_id:
                continue
                
            pdf_id = ev.get("PDF_ID")
            if pdf_id and pdf_id not in papers_seen:
                paper_node = GraphNode(
                    NodeID=pdf_id,
                    NodeType=NodeType.PAPER,
                    Version=ev.get("ParserVersion", 1),
                    Attributes={"PDF_ID": pdf_id}
                )
                graph.add_node(paper_node)
                papers_seen.add(pdf_id)
                
            attrs = {k: v for k, v in ev.items() if k not in ["ObjectID"]}
            
            node = GraphNode(
                NodeID=node_id,
                NodeType=NodeType.EVIDENCE,
                Version=ev.get("ParserVersion", 1),
                SourceIDs=[pdf_id] if pdf_id else [],
                Confidence=ev.get("ConfidenceScore", 1.0),
                Attributes=attrs
            )
            graph.add_node(node)
            
        return context

class EdgeBuilderStage(GraphPipelineStage):
    def run(self, context: GraphContext) -> GraphContext:
        graph = context.Graph
        
        # 1. Map entities to their source evidence
        for ent in context.RawEntities:
            ent_id = ent.get("ObjectID")
            sources = ent.get("SourceEvidenceIDs", [])
            for src_id in sources:
                # Add MENTIONS edge from Evidence to Entity
                # Wait, usually Paper/Evidence MENTIONS Entity
                edge = GraphEdge(
                    EdgeID=str(uuid.uuid4()),
                    EdgeType=EdgeType.MENTIONS,
                    SourceNode=src_id,
                    TargetNode=ent_id,
                    EvidenceIDs=[src_id]
                )
                graph.add_edge(edge)
                
        # 2. Map Evidence to Paper
        for ev in context.RawEvidence:
            ev_id = ev.get("ObjectID")
            pdf_id = ev.get("PDF_ID")
            if pdf_id:
                edge = GraphEdge(
                    EdgeID=str(uuid.uuid4()),
                    EdgeType=EdgeType.PART_OF,
                    SourceNode=ev_id,
                    TargetNode=pdf_id,
                    EvidenceIDs=[ev_id]
                )
                graph.add_edge(edge)
                
        return context

class ValidationStage(GraphPipelineStage):
    def run(self, context: GraphContext) -> GraphContext:
        validator = GraphValidator(context.Graph)
        success, errors = validator.validate()
        context.Errors.extend(errors)
        if not success:
            context.Metrics["ValidationPassed"] = False
        else:
            context.Metrics["ValidationPassed"] = True
        return context

class GraphStatisticsStage(GraphPipelineStage):
    def run(self, context: GraphContext) -> GraphContext:
        stats = GraphStatistics(context.Graph)
        metrics = stats.generate_metrics()
        context.Metrics.update(metrics)
        return context

class StorageStage(GraphPipelineStage):
    def __init__(self, base_dir: str):
        self.base_dir = base_dir
        
    def run(self, context: GraphContext) -> GraphContext:
        # Save graph
        sm = GraphStorageManager(base_dir=self.base_dir)
        sm.save_graph(context.Graph, context.Metrics)
        return context
