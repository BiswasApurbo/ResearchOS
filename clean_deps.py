import os
import re

engines = [
    "scripts/connector_layer/pyproject.toml",
    "scripts/pdf_engine/pyproject.toml",
    "scripts/parsing_engine/pyproject.toml",
    "scripts/evidence_engine/pyproject.toml",
    "scripts/entity_engine/pyproject.toml",
    "scripts/graph_engine/pyproject.toml",
    "scripts/taxonomy_engine/pyproject.toml",
    "scripts/contradiction_engine/pyproject.toml",
    "scripts/gap_engine/pyproject.toml",
]

for toml_path in engines:
    if os.path.exists(toml_path):
        with open(toml_path, "r") as f:
            content = f.read()
        
        # Remove old inter-engine dependencies
        content = re.sub(r'\s*"researchos-(?!core)[^"]+",\n', '', content)
        content = re.sub(r'\s*"researchos-(?!core)[^"]+"(?!,)\n', '\n', content)
        
        # Remove old [tool.uv.sources]
        content = re.sub(r'\[tool\.uv\.sources\].*?(?=\n\[|$)', '', content, flags=re.DOTALL)
        
        # Add researchos-core to dependencies if not there
        if "researchos-core" not in content:
            # Find dependencies = [ ... ]
            dep_match = re.search(r'dependencies\s*=\s*\[(.*?)\]', content, flags=re.DOTALL)
            if dep_match:
                deps_content = dep_match.group(1)
                new_deps = deps_content.strip()
                if new_deps and not new_deps.endswith(","):
                    new_deps += ","
                new_deps += '\n    "researchos-core",\n'
                content = content.replace(dep_match.group(0), f"dependencies = [\n{new_deps}]")
        
        # Add [tool.uv.sources] for researchos-core
        if "[tool.uv.sources]" not in content:
            content += '\n[tool.uv.sources]\nresearchos-core = { path = "../core", editable = true }\n'
            
        with open(toml_path, "w") as f:
            f.write(content.strip() + "\n")
            
print("Dependencies cleaned and researchos-core added.")
