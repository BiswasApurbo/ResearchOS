
import networkx as nx
from researchos.graph_engine.graph.graph import KnowledgeGraph
from researchos.graph_engine.graph.node import GraphNode
from researchos.graph_engine.graph.schema import EdgeType, NodeType


class GraphNeighborhood:
    def __init__(self, graph: KnowledgeGraph):
        self.graph = graph
        self.nx_graph = graph.get_nx_graph()
        
    def neighbors(self, node_id: str, radius: int = 1) -> list[GraphNode]:
        try:
            # Get ego graph (neighborhood up to radius)
            ego = nx.ego_graph(self.nx_graph, node_id, radius=radius, undirected=True)
            return [self.graph.get_node(n) for n in ego.nodes if n != node_id]
        except nx.NodeNotFound:
            return []
            
    def papers_using_method(self, method_node_id: str) -> list[GraphNode]:
        # Traces back from METHOD entity via USES or MENTIONS to a PAPER node
        # In this simplified model, an entity traces to Evidence which traces to Paper
        results = set()
        
        # Traverse in edges to find evidence using this method
        for u, v, data in self.nx_graph.in_edges(method_node_id, data=True):
            node_u = self.graph.get_node(u)
            if node_u and node_u.NodeType == NodeType.EVIDENCE:
                # Find paper for this evidence
                for pu, pv, pdata in self.nx_graph.in_edges(u, data=True):
                    if pdata.get("EdgeType") == EdgeType.PART_OF:
                        paper_node = self.graph.get_node(pu)
                        if paper_node and paper_node.NodeType == NodeType.PAPER:
                            results.add(paper_node)
        return list(results)
        
    def datasets_used_by_model(self, model_node_id: str) -> list[GraphNode]:
        # Models TRAINED_ON or TESTED_ON Datasets
        results = set()
        for u, v, data in self.nx_graph.edges(model_node_id, data=True):
            if data.get("EdgeType") in {EdgeType.TRAINED_ON, EdgeType.TESTED_ON}:
                dataset = self.graph.get_node(v)
                if dataset and dataset.Attributes.get("EntityType") == "Dataset":
                    results.add(dataset)
        return list(results)
