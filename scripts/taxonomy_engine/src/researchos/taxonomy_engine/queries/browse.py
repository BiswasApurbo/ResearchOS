
import networkx as nx
from researchos.taxonomy_engine.taxonomy.hierarchy import TaxonomyHierarchy
from researchos.taxonomy_engine.taxonomy.node import TaxonomyNode


class TaxonomyBrowser:
    def __init__(self, hierarchy: TaxonomyHierarchy):
        self.hierarchy = hierarchy
        self.nx_graph = hierarchy.get_nx_graph()
        
    def children(self, node_id: str) -> list[TaxonomyNode]:
        try:
            successors = list(self.nx_graph.successors(node_id))
            return [self.hierarchy.get_node(n) for n in successors]
        except nx.NetworkXError:
            return []
            
    def parent(self, node_id: str) -> TaxonomyNode | None:
        try:
            predecessors = list(self.nx_graph.predecessors(node_id))
            if predecessors:
                return self.hierarchy.get_node(predecessors[0])
        except nx.NetworkXError:
            pass
        return None
        
    def ancestors(self, node_id: str) -> list[TaxonomyNode]:
        try:
            anc = nx.ancestors(self.nx_graph, node_id)
            return [self.hierarchy.get_node(n) for n in anc]
        except nx.NetworkXError:
            return []
            
    def descendants(self, node_id: str) -> list[TaxonomyNode]:
        try:
            desc = nx.descendants(self.nx_graph, node_id)
            return [self.hierarchy.get_node(n) for n in desc]
        except nx.NetworkXError:
            return []
            
    def entity_path(self, node_id: str) -> list[TaxonomyNode]:
        # Returns path from Root to this node
        try:
            path = nx.shortest_path(self.nx_graph, target=node_id)
            # Find the path that starts with root (in-degree 0)
            for src, p in path.items():
                if self.nx_graph.in_degree(src) == 0:
                    return [self.hierarchy.get_node(n) for n in p]
        except nx.NetworkXError:
            pass
        return []
        
    def browse_tree(self, root_id: str | None = None, depth: int = 0) -> str:
        # Simple string representation of the tree
        if not root_id:
            roots = [n for n, d in self.nx_graph.in_degree() if d == 0]
            if not roots:
                return ""
            root_id = roots[0]
            
        node = self.hierarchy.get_node(root_id)
        if not node:
            return ""
            
        result = "  " * depth + f"- {node.Name} ({node.NodeType.value})\n"
        for child in self.children(root_id):
            result += self.browse_tree(child.TaxonomyID, depth + 1)
        return result
