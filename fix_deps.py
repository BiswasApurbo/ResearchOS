import os

# We will rewrite the pyproject.toml files to REMOVE inter-engine dependencies,
# EXCEPT for evidence_engine which legitimately depends on parsing_engine's BaseParsedObject.

deps_map = {
    "evidence_engine": ["parsing_engine"],
    "entity_engine": [],
    "graph_engine": [],
    "taxonomy_engine": [],
    "contradiction_engine": [],
    "gap_engine": [],
}

for engine, deps in deps_map.items():
    toml_path = f"scripts/{engine}/pyproject.toml"
    if os.path.exists(toml_path):
        with open(toml_path, "r") as f:
            content = f.read()
            
        import re
        dep_match = re.search(r'dependencies\s*=\s*\[(.*?)\]', content, flags=re.DOTALL)
        if dep_match:
            deps_content = dep_match.group(1).strip()
            
            new_lines = []
            if deps_content:
                # keep existing non-researchos dependencies
                lines = deps_content.split(",")
                for line in lines:
                    if line.strip() and not ("researchos-" in line and "researchos-core" not in line):
                        new_lines.append(line.strip())
                        
            # add engine deps
            for d in deps:
                pkg_name = f"researchos-{d.replace('_', '-')}"
                new_lines.append(f'"{pkg_name}"')
                
            new_deps_str = ",\n    ".join(new_lines)
            content = content.replace(dep_match.group(0), f"dependencies = [\n    {new_deps_str}\n]")
            
        # Re-write tool.uv.sources
        sources_match = re.search(r'\[tool\.uv\.sources\].*?(?=\n\[|$)', content, flags=re.DOTALL)
        sources = "[tool.uv.sources]\nresearchos-core = { path = \"../core\", editable = true }\n"
        for d in deps:
            pkg_name = f"researchos-{d.replace('_', '-')}"
            sources += f'{pkg_name} = {{ path = "../{d}", editable = true }}\n'
            
        if sources_match:
            content = content.replace(sources_match.group(0), sources.strip())
        else:
            content += "\n" + sources.strip()
            
        with open(toml_path, "w") as f:
            f.write(content)

print("Dependencies fixed.")
