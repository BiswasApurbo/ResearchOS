
import networkx as nx
from researchos.graph_engine.graph.graph import KnowledgeGraph


class GraphStatistics:
    def __init__(self, graph: KnowledgeGraph):
        self.graph = graph
        self.nx_graph = graph.get_nx_graph()
        
    def generate_metrics(self) -> dict:
        nodes = len(self.nx_graph.nodes)
        edges = len(self.nx_graph.edges)
        
        if nodes == 0:
            return {"NodeCount": 0, "EdgeCount": 0}
            
        # Treat as undirected for components
        undirected = self.nx_graph.to_undirected()
        connected_components = nx.number_connected_components(undirected)
        largest_cc = len(max(nx.connected_components(undirected), key=len))
        
        avg_degree = sum(dict(self.nx_graph.degree()).values()) / nodes
        
        return {
            "NodeCount": nodes,
            "EdgeCount": edges,
            "ConnectedComponents": connected_components,
            "LargestConnectedComponent": largest_cc,
            "AverageDegree": avg_degree
        }
        
    def entity_frequency(self) -> dict[str, int]:
        freq = {}
        for node in self.graph.get_all_nodes():
            if node.NodeType.value == "CanonicalEntity":
                # Assuming OccurrenceCount is in Attributes
                freq[node.Attributes.get("CanonicalName", node.NodeID)] = node.Attributes.get("OccurrenceCount", 1)
        return freq
        
    def top_connected_entities(self, top_k: int = 10) -> list[tuple[str, int]]:
        degrees = dict(self.nx_graph.degree())
        # Filter for entities
        entity_degrees = {}
        for node_id, deg in degrees.items():
            node = self.graph.get_node(node_id)
            if node and node.NodeType.value == "CanonicalEntity":
                name = node.Attributes.get("CanonicalName", node_id)
                entity_degrees[name] = deg
                
        sorted_entities = sorted(entity_degrees.items(), key=lambda x: x[1], reverse=True)
        return sorted_entities[:top_k]
