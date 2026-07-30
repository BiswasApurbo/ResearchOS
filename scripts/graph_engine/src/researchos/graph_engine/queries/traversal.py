
import networkx as nx
from researchos.graph_engine.graph.edge import GraphEdge
from researchos.graph_engine.graph.graph import KnowledgeGraph
from researchos.graph_engine.graph.schema import EdgeType


class GraphTraversal:
    def __init__(self, graph: KnowledgeGraph):
        self.graph = graph
        self.nx_graph = graph.get_nx_graph()
        
    def all_supporting_evidence(self, node_id: str) -> list[GraphEdge]:
        return self._get_edges_by_type(node_id, EdgeType.SUPPORTS)
        
    def contradicting_evidence(self, node_id: str) -> list[GraphEdge]:
        return self._get_edges_by_type(node_id, EdgeType.CONTRADICTS)
        
    def shortest_path(self, source_id: str, target_id: str) -> list[str]:
        try:
            return nx.shortest_path(self.nx_graph, source=source_id, target=target_id)
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            return []
            
    def _get_edges_by_type(self, node_id: str, edge_type: EdgeType) -> list[GraphEdge]:
        results = []
        for u, v, data in self.nx_graph.edges(node_id, data=True):
            if data.get("EdgeType") == edge_type:
                results.append(self.graph.get_edge(data["key"]))
        for u, v, data in self.nx_graph.in_edges(node_id, data=True):
            if data.get("EdgeType") == edge_type:
                results.append(self.graph.get_edge(data["key"]))
        return results
