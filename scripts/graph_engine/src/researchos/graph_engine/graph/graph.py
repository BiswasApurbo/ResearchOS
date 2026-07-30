
import networkx as nx

from .edge import GraphEdge
from .node import GraphNode


class KnowledgeGraph:
    def __init__(self):
        self._graph = nx.DiGraph()
        self._nodes: dict[str, GraphNode] = {}
        self._edges: dict[str, GraphEdge] = {}
        
    def add_node(self, node: GraphNode):
        self._nodes[node.NodeID] = node
        self._graph.add_node(node.NodeID, **node.model_dump())
        
    def add_edge(self, edge: GraphEdge):
        self._edges[edge.EdgeID] = edge
        self._graph.add_edge(edge.SourceNode, edge.TargetNode, key=edge.EdgeID, **edge.model_dump())
        
    def get_node(self, node_id: str) -> GraphNode | None:
        return self._nodes.get(node_id)
        
    def get_edge(self, edge_id: str) -> GraphEdge | None:
        return self._edges.get(edge_id)
        
    def get_all_nodes(self) -> list[GraphNode]:
        return list(self._nodes.values())
        
    def get_all_edges(self) -> list[GraphEdge]:
        return list(self._edges.values())
        
    def get_nx_graph(self) -> nx.DiGraph:
        return self._graph
