import os
from pathlib import Path


def get_imports(filepath):
    imports = []
    with open(filepath, 'r') as f:
        for line in f:
            if line.startswith('import ') or line.startswith('from '):
                imports.append(line.strip())
    return imports

def audit_directory(dir_path):
    imports = []
    for root, _, files in os.walk(dir_path):
        for file in files:
            if file.endswith('.py'):
                path = os.path.join(root, file)
                imports.extend(get_imports(path))
    return imports

if __name__ == "__main__":
    parsing_dir = Path("../parsing_engine/src")
    evidence_dir = Path("../evidence_engine/src")
    entity_dir = Path("../entity_engine/src")
    
    parsing_imports = audit_directory(parsing_dir)
    evidence_imports = audit_directory(evidence_dir)
    entity_imports = audit_directory(entity_dir)
    
    p_violations = [i for i in parsing_imports if 'graph_engine' in i or 'KnowledgeGraph' in i]
    ev_violations = [i for i in evidence_imports if 'graph_engine' in i or 'KnowledgeGraph' in i]
    en_violations = [i for i in entity_imports if 'graph_engine' in i or 'KnowledgeGraph' in i]
    
    print("Dependency Audit Results:")
    print(f"Parsing Engine -> Graph Engine imports: {len(p_violations)}")
    print(f"Evidence Engine -> Graph Engine imports: {len(ev_violations)}")
    print(f"Entity Engine -> Graph Engine imports: {len(en_violations)}")
    
    if len(p_violations) == 0 and len(ev_violations) == 0 and len(en_violations) == 0:
        print("PASS: Architecture isolation confirmed.")
    else:
        print("FAIL: Found illegal dependencies.")
