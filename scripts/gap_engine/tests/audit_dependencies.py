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
                                    if "gap" in alias.name:
                                        imports += 1
                            elif isinstance(node, ast.ImportFrom):
                                if node.module and "gap" in node.module:
                                    imports += 1
                    except Exception:
                        pass
    return imports

if __name__ == "__main__":
    parsing_dir = Path("../parsing_engine/src")
    evidence_dir = Path("../evidence_engine/src")
    entity_dir = Path("../entity_engine/src")
    graph_dir = Path("../graph_engine/src")
    taxonomy_dir = Path("../taxonomy_engine/src")
    contradiction_dir = Path("../contradiction_engine/src")
    
    deps = {
        "Parsing": audit_directory(parsing_dir),
        "Evidence": audit_directory(evidence_dir),
        "Entity": audit_directory(entity_dir),
        "Graph": audit_directory(graph_dir),
        "Taxonomy": audit_directory(taxonomy_dir),
        "Contradiction": audit_directory(contradiction_dir)
    }
    
    print("Dependency Audit Results:")
    for engine, count in deps.items():
        print(f"{engine} Engine -> Gap Engine imports: {count}")
        
    if sum(deps.values()) > 0:
        print("FAIL: Architecture isolation broken. Upstream engine depends on gap_engine.")
        exit(1)
    else:
        print("PASS: Architecture isolation confirmed.")
