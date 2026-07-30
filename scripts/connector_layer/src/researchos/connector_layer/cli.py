import asyncio

import typer

from .orchestrator import Orchestrator

app = typer.Typer(help="ResearchOS V1 Connector Layer CLI")

@app.command()
def search(
    query: str = typer.Option(..., "--query", help="The Boolean search string"),
    output: str = typer.Option("../../projects/dynamic-noise-injection-review/01_literature/PaperMetadata.csv", "--output", help="Path to PaperMetadata.csv")
):
    """
    Executes a literature search session and appends results to the target ResearchOS project.
    """
    typer.echo(f"Starting ResearchOS Search for: {query}")
    orchestrator = Orchestrator(output_path=output)
    asyncio.run(orchestrator.run(query))

if __name__ == "__main__":
    app()
