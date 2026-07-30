import os

engines = [
    "scripts/pdf_engine/pyproject.toml",
    "scripts/parsing_engine/pyproject.toml",
    "scripts/evidence_engine/pyproject.toml",
    "scripts/entity_engine/pyproject.toml",
    "scripts/graph_engine/pyproject.toml",
    "scripts/taxonomy_engine/pyproject.toml",
    "scripts/contradiction_engine/pyproject.toml",
    "scripts/gap_engine/pyproject.toml",
]

setuptools_config = """
[build-system]
requires = ["setuptools>=61.0"]
build-backend = "setuptools.build_meta"

[tool.setuptools.packages.find]
where = ["."]
include = ["src*"]
"""

for toml_path in engines:
    if os.path.exists(toml_path):
        with open(toml_path, "r") as f:
            content = f.read()
            
        if "[build-system]" not in content:
            content += "\n" + setuptools_config
            
        with open(toml_path, "w") as f:
            f.write(content)
            
print("Setuptools config added to all engines.")
