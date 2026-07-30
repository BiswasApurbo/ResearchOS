import json
import uuid
from collections import defaultdict

import pyarrow.parquet as pq
from researchos.taxonomy_engine.pipeline.context import TaxonomyContext
from researchos.taxonomy_engine.pipeline.interfaces import TaxonomyPipelineStage
from researchos.taxonomy_engine.queries.statistics import TaxonomyStatistics
from researchos.taxonomy_engine.storage.manager import TaxonomyStorageManager
from researchos.taxonomy_engine.taxonomy.hierarchy import TaxonomyEdge
from researchos.taxonomy_engine.taxonomy.node import TaxonomyNode
from researchos.taxonomy_engine.taxonomy.schema import (
    TaxonomyEdgeType,
    TaxonomyNodeType,
)
from researchos.taxonomy_engine.validation.validator import TaxonomyValidator


class LoadGraphStage(TaxonomyPipelineStage):
    def run(self, context: TaxonomyContext) -> TaxonomyContext:
        if context.GraphNodesPath.exists():
            context.RawGraphNodes = pq.read_table(str(context.GraphNodesPath)).to_pylist()
            for d in context.RawGraphNodes:
                for k, v in d.items():
                    if isinstance(v, str) and (v.startswith('{') or v.startswith('[')):
                        try:
                            d[k] = json.loads(v)
                        except json.JSONDecodeError:
                            pass
                            
        if context.GraphEdgesPath.exists():
            context.RawGraphEdges = pq.read_table(str(context.GraphEdgesPath)).to_pylist()
            for d in context.RawGraphEdges:
                for k, v in d.items():
                    if isinstance(v, str) and (v.startswith('{') or v.startswith('[')):
                        try:
                            d[k] = json.loads(v)
                        except json.JSONDecodeError:
                            pass
                            
        if context.EntityParquetPath.exists():
            context.RawEntities = pq.read_table(str(context.EntityParquetPath)).to_pylist()
            
        return context

class EntityGroupingStage(TaxonomyPipelineStage):
    def run(self, context: TaxonomyContext) -> TaxonomyContext:
        # Group entities by EvidenceType which translates to TaxonomyNodeType
        groups = defaultdict(list)
        for node in context.RawGraphNodes:
            if node.get("NodeType") == "CanonicalEntity":
                attrs = node.get("Attributes", {})
                ent_type = attrs.get("EntityType")
                if ent_type:
                    groups[ent_type].append(node)
        context.Metrics["GroupedEntities"] = dict(groups)
        return context

class HierarchyConstructionStage(TaxonomyPipelineStage):
    def run(self, context: TaxonomyContext) -> TaxonomyContext:
        hierarchy = context.Hierarchy
        groups = context.Metrics.get("GroupedEntities", {})
        
        # 1. Create Root
        root_id = str(uuid.uuid4())
        root = TaxonomyNode(
            TaxonomyID=root_id,
            Name="ResearchOS Root Taxonomy",
            NodeType=TaxonomyNodeType.ROOT,
            Level=0
        )
        hierarchy.add_node(root)
        
        # 2. Map EntityType to Family Nodes
        type_mapping = {
            "Method": TaxonomyNodeType.METHOD_FAMILY,
            "Dataset": TaxonomyNodeType.DATASET_FAMILY,
            "Metric": TaxonomyNodeType.METRIC_FAMILY,
            "Task": TaxonomyNodeType.TASK,
            "Domain": TaxonomyNodeType.APPLICATION_DOMAIN
        }
        
        for ent_type, nodes in groups.items():
            tax_type = type_mapping.get(ent_type, TaxonomyNodeType.CATEGORY)
            cat_id = str(uuid.uuid4())
            
            supported_entities = [n["NodeID"] for n in nodes]
            # Accumulate evidence
            supported_evidence = set()
            for n in nodes:
                supported_evidence.update(n.get("SourceIDs", []))
                
            cat_node = TaxonomyNode(
                TaxonomyID=cat_id,
                Name=f"{ent_type}s",
                NodeType=tax_type,
                Level=1,
                ParentID=root_id,
                SupportingEntityIDs=supported_entities,
                SupportingEvidenceIDs=list(supported_evidence)
            )
            hierarchy.add_node(cat_node)
            
            # Add edge Root -> Category
            hierarchy.add_edge(TaxonomyEdge(
                EdgeID=str(uuid.uuid4()),
                EdgeType=TaxonomyEdgeType.HAS_CHILD,
                SourceID=root_id,
                TargetID=cat_id,
                EvidenceIDs=list(supported_evidence) # Or generic
            ))
            
            # Map canonical entities to instances
            for n in nodes:
                inst_id = str(uuid.uuid4())
                name = n.get("Attributes", {}).get("CanonicalName", n["NodeID"])
                evidence = n.get("SourceIDs", [])
                
                inst_node = TaxonomyNode(
                    TaxonomyID=inst_id,
                    Name=name,
                    NodeType=TaxonomyNodeType.SUBCATEGORY,
                    Level=2,
                    ParentID=cat_id,
                    SupportingEntityIDs=[n["NodeID"]],
                    SupportingEvidenceIDs=evidence
                )
                hierarchy.add_node(inst_node)
                hierarchy.add_edge(TaxonomyEdge(
                    EdgeID=str(uuid.uuid4()),
                    EdgeType=TaxonomyEdgeType.HAS_CHILD,
                    SourceID=cat_id,
                    TargetID=inst_id,
                    EvidenceIDs=evidence
                ))
                
        return context

class ValidationStage(TaxonomyPipelineStage):
    def run(self, context: TaxonomyContext) -> TaxonomyContext:
        validator = TaxonomyValidator(context.Hierarchy)
        success, errors = validator.validate()
        context.Errors.extend(errors)
        context.Metrics["ValidationPassed"] = success
        return context

class StatisticsStage(TaxonomyPipelineStage):
    def run(self, context: TaxonomyContext) -> TaxonomyContext:
        stats = TaxonomyStatistics(context.Hierarchy)
        context.Metrics.update(stats.generate_metrics())
        return context

class StorageStage(TaxonomyPipelineStage):
    def __init__(self, base_dir: str):
        self.base_dir = base_dir
        
    def run(self, context: TaxonomyContext) -> TaxonomyContext:
        sm = TaxonomyStorageManager(self.base_dir)
        sm.save_taxonomy(context.Hierarchy, context.Metrics)
        return context
