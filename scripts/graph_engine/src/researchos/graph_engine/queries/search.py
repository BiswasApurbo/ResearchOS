
from researchos.graph_engine.graph.graph import KnowledgeGraph
from researchos.graph_engine.graph.node import GraphNode
from researchos.graph_engine.graph.schema import NodeType


class GraphSearch:
    def __init__(self, graph: KnowledgeGraph):
        self.graph = graph
        
    def find_entity(self, query: str, node_type: NodeType | None = None) -> list[GraphNode]:
        results = []
        for node in self.graph.get_all_nodes():
            if node_type and node.NodeType != node_type:
                continue
                
            # Search by canonical name, alias, etc. contained in Attributes
            name = node.Attributes.get("CanonicalName", "").lower()
            aliases = [a.lower() for a in node.Attributes.get("Aliases", [])]
            
            q_lower = query.lower()
            if q_lower in name or any(q_lower in a for a in aliases):
                results.append(node)
                
        return results
