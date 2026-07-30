import pyarrow.parquet as pq
from researchos.writing_engine.pipeline.context import WritingContext
from researchos.writing_engine.pipeline.interfaces import WritingPipelineStage
from researchos.writing_engine.writing.models import DocumentSection, ReviewDraft


class LoadSynthesisAndCitationsStage(WritingPipelineStage):
    def run(self, context: WritingContext) -> WritingContext:
        try:
            # Load SynthesisSections
            if context.SynthesisSectionsPath and context.SynthesisSectionsPath.exists():
                df = pq.read_table(str(context.SynthesisSectionsPath)).to_pandas()
                context.RawSynthesis = df.to_dict("records")
                
            # Load ResearchNarrative
            if context.ResearchNarrativePath and context.ResearchNarrativePath.exists():
                df = pq.read_table(str(context.ResearchNarrativePath)).to_pandas()
                context.RawNarratives = df.to_dict("records")
                
            # Load ComparisonTables
            if context.ComparisonTablePath and context.ComparisonTablePath.exists():
                df = pq.read_table(str(context.ComparisonTablePath)).to_pandas()
                context.RawComparisons = df.to_dict("records")
                
            # Load Consensus
            if context.ConsensusPath and context.ConsensusPath.exists():
                df = pq.read_table(str(context.ConsensusPath)).to_pandas()
                context.RawConsensus = df.to_dict("records")
                
            # Load Citations
            if context.CitationPath and context.CitationPath.exists():
                df = pq.read_table(str(context.CitationPath)).to_pandas()
                context.RawCitations = df.to_dict("records")
                for c in context.RawCitations:
                    context.CitationMap[c["DOI"]] = c["CitationKey"]
                    context.CitationMap[c["PaperID"]] = c["CitationKey"]
        except Exception as e:
            context.Errors.append(f"Load failed: {e!s}")
        return context

class IntroductionBuilderStage(WritingPipelineStage):
    def run(self, context: WritingContext) -> WritingContext:
        lines = ["This systematic review analyzes the state of the field based on the provided corpus."]
        if context.RawSynthesis:
            themes = [s["ThemeName"] for s in context.RawSynthesis]
            lines.append(f"We structured this review around the following core themes: {', '.join(themes)}.")
        context.Introduction = " ".join(lines)
        return context

class RelatedWorkBuilderStage(WritingPipelineStage):
    def run(self, context: WritingContext) -> WritingContext:
        lines = []
        for n in context.RawNarratives:
            lines.append(f"### {n.get('ThemeName', 'Theme')}")
            lines.append(n.get("ParagraphText", ""))
            lines.append("")
        context.RelatedWork = "\n".join(lines) if lines else "No related work narratives generated."
        return context

class MethodsComparisonBuilderStage(WritingPipelineStage):
    def run(self, context: WritingContext) -> WritingContext:
        models = [c for c in context.RawComparisons if c.get("Model") != "N/A"]
        if models:
            lines = ["| Model | Paper |", "|---|---|"]
            for m in models:
                paper = m.get("PaperID", "unknown")
                cit = context.CitationMap.get(paper, paper)
                lines.append(f"| {m['Model']} | [@{cit}] |")
            context.MethodsComparison = "\n".join(lines)
        else:
            context.MethodsComparison = "No methodology comparisons identified."
        return context

class ResultsComparisonBuilderStage(WritingPipelineStage):
    def run(self, context: WritingContext) -> WritingContext:
        datasets = [c for c in context.RawComparisons if c.get("Dataset") != "N/A"]
        if datasets:
            lines = ["| Dataset | Paper |", "|---|---|"]
            for d in datasets:
                paper = d.get("PaperID", "unknown")
                cit = context.CitationMap.get(paper, paper)
                lines.append(f"| {d['Dataset']} | [@{cit}] |")
            context.ResultsComparison = "\n".join(lines)
        else:
            context.ResultsComparison = "No dataset benchmarks identified."
        return context

class ResearchGapsBuilderStage(WritingPipelineStage):
    def run(self, context: WritingContext) -> WritingContext:
        lines = []
        for s in context.RawSynthesis:
            if s.get("ThemeName") == "Research Gaps":
                for p in s.get("Problem", []):
                    lines.append(f"- {p}")
        context.ResearchGaps = "\n".join(lines) if lines else "No open research gaps identified."
        return context

class DiscussionBuilderStage(WritingPipelineStage):
    def run(self, context: WritingContext) -> WritingContext:
        lines = []
        for c in context.RawConsensus:
            lines.append(f"**{c.get('ThemeName')}**: {c.get('Statement')}")
        context.Discussion = "\n\n".join(lines) if lines else "No consensus/conflict records available for discussion."
        return context

class FutureDirectionsBuilderStage(WritingPipelineStage):
    def run(self, context: WritingContext) -> WritingContext:
        lines = []
        for s in context.RawSynthesis:
            for p in s.get("FutureDirections", []):
                lines.append(f"- {p}")
        context.FutureDirections = "\n".join(lines) if lines else "No future directions recorded."
        return context

class ConclusionBuilderStage(WritingPipelineStage):
    def run(self, context: WritingContext) -> WritingContext:
        context.Conclusion = "In conclusion, this automated synthesis demonstrates the structured thematic extraction of the corpus."
        return context

class DraftAssemblyStage(WritingPipelineStage):
    def run(self, context: WritingContext) -> WritingContext:
        draft = ReviewDraft(Title="Automated Literature Review")
        
        sections = [
            ("Introduction", context.Introduction, 1),
            ("Related Work", context.RelatedWork, 2),
            ("Methods Comparison", context.MethodsComparison, 3),
            ("Results Comparison", context.ResultsComparison, 4),
            ("Discussion", context.Discussion, 5),
            ("Research Gaps", context.ResearchGaps, 6),
            ("Future Directions", context.FutureDirections, 7),
            ("Conclusion", context.Conclusion, 8)
        ]
        
        for title, content, order in sections:
            draft.Sections.append(DocumentSection(Title=title, Content=content, Order=order))
            
        context.Draft = draft
        return context
