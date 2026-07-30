
import networkx as nx
from researchos.graph_engine.graph.graph import KnowledgeGraph
from researchos.graph_engine.graph.schema import EdgeType


class GraphValidator:
    def __init__(self, graph: KnowledgeGraph):
        self.graph = graph
        self.nx_graph = graph.get_nx_graph()
        self.errors = []
        
    def validate(self) -> tuple[bool, list[str]]:
        self._check_dangling_nodes()
        self._check_self_loops()
        self._check_duplicate_edges()
        self._check_cycles()
        self._check_provenance()
        
        return len(self.errors) == 0, self.errors
        
    def _check_dangling_nodes(self):
        # A node is dangling if it has degree 0, but some nodes might legally be dangling if they are isolated components?
        # The prompt says "Reject dangling nodes". We'll report any node with degree 0.
        for node_id in self.nx_graph.nodes:
            if self.nx_graph.degree(node_id) == 0:
                self.errors.append(f"Dangling node detected: {node_id}")
                
    def _check_self_loops(self):
        loops = list(nx.nodes_with_selfloops(self.nx_graph))
        for node in loops:
            self.errors.append(f"Self-loop detected on node: {node}")
            
    def _check_duplicate_edges(self):
        # In a generic directed graph, duplicate edges (same source, target, type) shouldn't exist.
        # nx.DiGraph already overwrites duplicates, but we should verify our Edge list.
        seen = set()
        for edge in self.graph.get_all_edges():
            key = (edge.SourceNode, edge.TargetNode, edge.EdgeType)
            if key in seen:
                self.errors.append(f"Duplicate edge detected: {key}")
            seen.add(key)
            
    def _check_cycles(self):
        # Cycles are forbidden for PART_OF and DERIVED_FROM
        forbidden_cycle_types = {EdgeType.PART_OF, EdgeType.DERIVED_FROM}
        
        # Build subgraph with only forbidden edge types
        subgraph = nx.DiGraph()
        for edge in self.graph.get_all_edges():
            if edge.EdgeType in forbidden_cycle_types:
                subgraph.add_edge(edge.SourceNode, edge.TargetNode)
                
        try:
            cycles = list(nx.simple_cycles(subgraph))
            for cycle in cycles:
                self.errors.append(f"Forbidden cycle detected: {cycle}")
        except nx.NetworkXNoCycle:
            pass
            
    def _check_provenance(self):
        for edge in self.graph.get_all_edges():
            if not edge.EvidenceIDs:
                self.errors.append(f"Missing provenance (EvidenceIDs) on edge: {edge.EdgeID}")
