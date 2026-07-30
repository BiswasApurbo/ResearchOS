
import networkx as nx
from researchos.taxonomy_engine.taxonomy.hierarchy import TaxonomyHierarchy


class TaxonomyValidator:
    def __init__(self, hierarchy: TaxonomyHierarchy):
        self.hierarchy = hierarchy
        self.nx_graph = hierarchy.get_nx_graph()
        self.errors = []
        
    def validate(self) -> tuple[bool, list[str]]:
        self._check_cycles()
        self._check_multiple_parents()
        self._check_orphans()
        self._check_provenance()
        
        return len(self.errors) == 0, self.errors
        
    def _check_cycles(self):
        try:
            cycles = list(nx.simple_cycles(self.nx_graph))
            for cycle in cycles:
                self.errors.append(f"Cycle detected in taxonomy: {cycle}")
        except nx.NetworkXNoCycle:
            pass
            
    def _check_multiple_parents(self):
        # In a strict taxonomy tree, nodes shouldn't have multiple incoming HAS_CHILD edges
        for node_id in self.nx_graph.nodes:
            in_edges = list(self.nx_graph.in_edges(node_id))
            if len(in_edges) > 1:
                self.errors.append(f"Node {node_id} has multiple parents: {[e[0] for e in in_edges]}")
                
    def _check_orphans(self):
        for node_id in self.nx_graph.nodes:
            node = self.hierarchy.get_node(node_id)
            if node and node.NodeType.value != "Root":
                if self.nx_graph.in_degree(node_id) == 0:
                    self.errors.append(f"Orphan taxonomy node detected: {node_id}")
                    
    def _check_provenance(self):
        for edge in self.hierarchy.get_all_edges():
            if not edge.EvidenceIDs:
                self.errors.append(f"Missing provenance on taxonomy edge: {edge.EdgeID}")
