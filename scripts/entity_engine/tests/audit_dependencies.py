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
    entity_dir = Path("./src")
    
    parsing_imports = audit_directory(parsing_dir)
    evidence_imports = audit_directory(evidence_dir)
    entity_imports = audit_directory(entity_dir)
    
    parsing_violates = [i for i in parsing_imports if 'entity_engine' in i or 'Entity' in i and 'from researchos.entity_engine.objects' in i]
    evidence_violates = [i for i in evidence_imports if 'entity_engine' in i or 'Entity' in i and 'from researchos.entity_engine.objects' in i]
    
    print("Dependency Audit Results:")
    print(f"Parsing Engine -> Entity Engine imports: {len(parsing_violates)}")
    print(f"Evidence Engine -> Entity Engine imports: {len(evidence_violates)}")
    
    if len(parsing_violates) == 0 and len(evidence_violates) == 0:
        print("PASS: Architecture isolation confirmed.")
    else:
        print("FAIL: Found illegal dependencies.")
        print(parsing_violates)
        print(evidence_violates)
