
import pandas as pd
from researchos.citation_engine.citation.models import (
    FormattedCitation,
)
from researchos.citation_engine.pipeline.context import CitationContext
from researchos.citation_engine.pipeline.interfaces import CitationPipelineStage


class LoadMetadataStage(CitationPipelineStage):
    def run(self, context: CitationContext) -> CitationContext:
        try:
            if context.MetadataCSVPath and context.MetadataCSVPath.exists():
                df = pd.read_csv(str(context.MetadataCSVPath))
                context.RawMetadata = df.to_dict("records")
            else:
                context.Errors.append(f"Metadata CSV not found at {context.MetadataCSVPath}")
        except Exception as e:
            context.Errors.append(f"Failed to load metadata: {e!s}")
        return context

class AuthorNormalizationStage(CitationPipelineStage):
    def run(self, context: CitationContext) -> CitationContext:
        for paper in context.RawMetadata:
            # Simple author normalization: assume comma-separated list
            authors = paper.get("Authors", "")
            if isinstance(authors, str):
                normalized = []
                for a in authors.split(","):
                    a = a.strip()
                    if not a: continue
                    parts = a.split(" ")
                    if len(parts) > 1:
                        # Convert to Last, First
                        norm = f"{parts[-1]}, {' '.join(parts[:-1])}"
                    else:
                        norm = a
                    normalized.append(norm)
                paper["NormalizedAuthors"] = " and ".join(normalized)
            else:
                paper["NormalizedAuthors"] = "Unknown"
        return context

class DuplicateResolutionStage(CitationPipelineStage):
    def run(self, context: CitationContext) -> CitationContext:
        resolved = {}
        for paper in context.RawMetadata:
            doi = paper.get("DOI")
            if doi and doi not in resolved:
                resolved[doi] = paper
            elif not doi:
                pid = paper.get("PaperID", "unknown")
                resolved[pid] = paper
        context.ResolvedPapers = resolved
        return context

class CitationKeyStage(CitationPipelineStage):
    def run(self, context: CitationContext) -> CitationContext:
        keys_seen = set()
        for key, paper in context.ResolvedPapers.items():
            authors = paper.get("NormalizedAuthors", "Unknown").split(" and ")
            first_author = authors[0].split(",")[0].replace(" ", "") if authors else "Unknown"
            year = str(paper.get("Year", "0000"))
            
            base_key = f"{first_author}{year}"
            final_key = base_key
            suffix = ord('a')
            
            while final_key in keys_seen:
                final_key = f"{base_key}{chr(suffix)}"
                suffix += 1
                
            keys_seen.add(final_key)
            paper["CitationKey"] = final_key
            
        return context

class CitationFormattingStage(CitationPipelineStage):
    def run(self, context: CitationContext) -> CitationContext:
        for key, paper in context.ResolvedPapers.items():
            # Build FormattedCitation object
            cit = FormattedCitation(
                PaperID=str(paper.get("PaperID", "unknown")),
                DOI=str(paper.get("DOI", "")),
                CitationKey=str(paper.get("CitationKey", "")),
                BibTeX="",
                IEEE="",
                APA="",
                ACM="",
                Springer="",
                Elsevier=""
            )
            context.Citations.append(cit)
        return context

class BibTeXStage(CitationPipelineStage):
    def run(self, context: CitationContext) -> CitationContext:
        for cit in context.Citations:
            paper = context.ResolvedPapers.get(cit.DOI) or context.ResolvedPapers.get(cit.PaperID, {})
            title = paper.get("Title", "")
            authors = paper.get("NormalizedAuthors", "")
            year = paper.get("Year", "")
            venue = paper.get("Venue", "")
            
            bibtex = f"@article{{{cit.CitationKey},\n  title={{{title}}},\n  author={{{authors}}},\n  journal={{{venue}}},\n  year={{{year}}}\n}}"
            cit.BibTeX = bibtex
        return context

class IEEEStage(CitationPipelineStage):
    def run(self, context: CitationContext) -> CitationContext:
        for cit in context.Citations:
            paper = context.ResolvedPapers.get(cit.DOI) or context.ResolvedPapers.get(cit.PaperID, {})
            title = paper.get("Title", "")
            authors = paper.get("NormalizedAuthors", "").replace(" and ", ", ")
            year = paper.get("Year", "")
            venue = paper.get("Venue", "")
            
            ieee = f"{authors}, \"{title},\" in {venue}, {year}."
            cit.IEEE = ieee
        return context

class APAStage(CitationPipelineStage):
    def run(self, context: CitationContext) -> CitationContext:
        for cit in context.Citations:
            paper = context.ResolvedPapers.get(cit.DOI) or context.ResolvedPapers.get(cit.PaperID, {})
            title = paper.get("Title", "")
            authors = paper.get("NormalizedAuthors", "").replace(" and ", ", & ")
            year = paper.get("Year", "")
            venue = paper.get("Venue", "")
            
            apa = f"{authors} ({year}). {title}. {venue}."
            cit.APA = apa
            
            # Fill remaining for completeness
            cit.ACM = f"{authors}. {year}. {title}. {venue}."
            cit.Springer = f"{authors} ({year}) {title}. {venue}"
            cit.Elsevier = f"{authors}, {title}, {venue} ({year})."
            
        return context

class ValidationStage(CitationPipelineStage):
    def run(self, context: CitationContext) -> CitationContext:
        failures = sum(1 for c in context.Citations if not c.CitationKey or not c.PaperID)
        context.Metrics["validation_failures"] = failures
        if failures > 0:
            context.Errors.append(f"Validation failed: {failures} records are incomplete.")
        return context
