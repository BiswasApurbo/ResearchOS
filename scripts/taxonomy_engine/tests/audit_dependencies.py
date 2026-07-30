import ast
import os
from pathlib import Path


def audit_directory(dir_path: Path) -> int:
    imports = 0
    if not dir_path.exists():
        return imports
        
    for root, _, files in os.walk(dir_path):
        for file in files:
            if file.endswith(".py"):
                file_path = Path(root) / file
                with open(file_path, "r", encoding="utf-8") as f:
                    try:
                        tree = ast.parse(f.read(), filename=str(file_path))
                        for node in ast.walk(tree):
                            if isinstance(node, ast.Import):
                                for alias in node.names:
                                    if "taxonomy_engine" in alias.name or "taxonomy" in alias.name:
                                        imports += 1
                            elif isinstance(node, ast.ImportFrom):
                                if node.module and ("taxonomy_engine" in node.module or "taxonomy" in node.module):
                                    imports += 1
                    except Exception:
                        pass
    return imports

if __name__ == "__main__":
    parsing_dir = Path("../parsing_engine/src")
    evidence_dir = Path("../evidence_engine/src")
    entity_dir = Path("../entity_engine/src")
    graph_dir = Path("../graph_engine/src")
    
    parsing_imports = audit_directory(parsing_dir)
    evidence_imports = audit_directory(evidence_dir)
    entity_imports = audit_directory(entity_dir)
    graph_imports = audit_directory(graph_dir)
    
    print("Dependency Audit Results:")
    print(f"Parsing Engine -> Taxonomy Engine imports: {parsing_imports}")
    print(f"Evidence Engine -> Taxonomy Engine imports: {evidence_imports}")
    print(f"Entity Engine -> Taxonomy Engine imports: {entity_imports}")
    print(f"Graph Engine -> Taxonomy Engine imports: {graph_imports}")
    
    if parsing_imports > 0 or evidence_imports > 0 or entity_imports > 0 or graph_imports > 0:
        print("FAIL: Architecture isolation broken. Upstream engine depends on taxonomy_engine.")
        exit(1)
    else:
        print("PASS: Architecture isolation confirmed.")
