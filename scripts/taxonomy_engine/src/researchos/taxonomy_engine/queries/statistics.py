from typing import Any

import networkx as nx
from researchos.taxonomy_engine.taxonomy.hierarchy import TaxonomyHierarchy
from researchos.taxonomy_engine.taxonomy.schema import TaxonomyNodeType


class TaxonomyStatistics:
    def __init__(self, hierarchy: TaxonomyHierarchy):
        self.hierarchy = hierarchy
        self.nx_graph = hierarchy.get_nx_graph()
        
    def generate_metrics(self) -> dict[str, Any]:
        nodes = self.hierarchy.get_all_nodes()
        if not nodes:
            return {"NodeCount": 0}
            
        # Tree depth (longest path from root)
        roots = [n for n, d in self.nx_graph.in_degree() if d == 0]
        depth = 0
        if roots:
            try:
                paths = nx.single_source_shortest_path_length(self.nx_graph, roots[0])
                depth = max(paths.values())
            except Exception:
                pass
                
        # Average branching factor (out-degree of non-leaf nodes)
        out_degrees = [d for n, d in self.nx_graph.out_degree() if d > 0]
        avg_branching = sum(out_degrees) / len(out_degrees) if out_degrees else 0
        
        # Largest category (most descendants/entities)
        categories = [n for n in nodes if n.NodeType != TaxonomyNodeType.ROOT and n.NodeType != TaxonomyNodeType.SUBCATEGORY]
        largest_cat = None
        max_entities = 0
        total_entities = 0
        for cat in categories:
            ents = sum(len(self.hierarchy.get_node(c).SupportingEntityIDs) for c in nx.descendants(self.nx_graph, cat.TaxonomyID))
            ents += len(cat.SupportingEntityIDs)
            total_entities += ents
            if ents > max_entities:
                max_entities = ents
                largest_cat = cat.Name
                
        avg_entities = total_entities / len(categories) if categories else 0
        
        return {
            "NodeCount": len(nodes),
            "TreeDepth": depth,
            "AverageBranchingFactor": avg_branching,
            "LargestCategory": largest_cat,
            "AverageEntitiesPerCategory": avg_entities
        }
