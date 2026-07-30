from datetime import datetime

import networkx as nx
from pydantic import BaseModel, Field

from .node import TaxonomyNode
from .schema import TaxonomyEdgeType


class TaxonomyEdge(BaseModel):
    EdgeID: str
    EdgeType: TaxonomyEdgeType
    SourceID: str
    TargetID: str
    EvidenceIDs: list[str]
    Confidence: float = 1.0
    Timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")

class TaxonomyHierarchy:
    def __init__(self):
        self._graph = nx.DiGraph()
        self._nodes: dict[str, TaxonomyNode] = {}
        self._edges: dict[str, TaxonomyEdge] = {}
        
    def add_node(self, node: TaxonomyNode):
        self._nodes[node.TaxonomyID] = node
        self._graph.add_node(node.TaxonomyID, **node.model_dump())
        
    def add_edge(self, edge: TaxonomyEdge):
        self._edges[edge.EdgeID] = edge
        self._graph.add_edge(edge.SourceID, edge.TargetID, key=edge.EdgeID, **edge.model_dump())
        
    def get_node(self, node_id: str) -> TaxonomyNode | None:
        return self._nodes.get(node_id)
        
    def get_edge(self, edge_id: str) -> TaxonomyEdge | None:
        return self._edges.get(edge_id)
        
    def get_all_nodes(self) -> list[TaxonomyNode]:
        return list(self._nodes.values())
        
    def get_all_edges(self) -> list[TaxonomyEdge]:
        return list(self._edges.values())
        
    def get_nx_graph(self) -> nx.DiGraph:
        return self._graph
