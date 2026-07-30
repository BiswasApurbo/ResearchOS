import pyarrow.parquet as pq
from researchos.query_engine.pipeline.context import QueryContext
from researchos.query_engine.pipeline.interfaces import QueryPipelineStage
from researchos.query_engine.query.models import (
    AnswerOutput,
    EvidenceRetrieval,
    QueryIntent,
)


class QueryParserStage(QueryPipelineStage):
    def run(self, context: QueryContext) -> QueryContext:
        q = context.QueryString.lower()
        if "dataset" in q:
            context.Intent = QueryIntent.DATASET
            # Extract keywords after "dataset"
            context.Keywords = [w for w in q.split() if len(w) > 3 and w not in ["which", "what", "datasets", "dataset", "are"]]
        elif "method" in q or "use" in q or "outperform" in q:
            context.Intent = QueryIntent.METHOD
            context.Keywords = [w for w in q.split() if len(w) > 3 and w not in ["which", "papers", "use", "outperform"]]
        elif "contradiction" in q:
            context.Intent = QueryIntent.CONTRADICTION
            context.Keywords = [w for w in q.split() if len(w) > 3 and w not in ["what", "contradictions", "exist", "regarding"]]
        elif "gap" in q:
            context.Intent = QueryIntent.GAP
            context.Keywords = [w for w in q.split() if len(w) > 3 and w not in ["what", "research", "gaps", "exist", "in"]]
        else:
            context.Intent = QueryIntent.UNKNOWN
            context.Keywords = q.split()
        return context

class EntityResolutionStage(QueryPipelineStage):
    def run(self, context: QueryContext) -> QueryContext:
        try:
            if context.EntityPath and context.EntityPath.exists():
                df = pq.read_table(str(context.EntityPath)).to_pandas()
                # Simple exact/substring match for keywords against EntityName
                for kw in context.Keywords:
                    matches = df[df['EntityName'].str.contains(kw, case=False, na=False)]
                    if not matches.empty:
                        context.ResolvedEntityIDs.extend(matches['CanonicalID'].tolist())
        except Exception as e:
            context.Errors.append(f"Entity resolution failed: {e}")
        return context

class GraphTraversalStage(QueryPipelineStage):
    def run(self, context: QueryContext) -> QueryContext:
        # In a real engine, this traverses GraphEdges. For now, we mock finding nodes.
        if context.ResolvedEntityIDs:
            context.TraversedNodes = context.ResolvedEntityIDs.copy()
        return context

class EvidenceRetrievalStage(QueryPipelineStage):
    def run(self, context: QueryContext) -> QueryContext:
        try:
            if context.EvidencePath and context.EvidencePath.exists():
                df = pq.read_table(str(context.EvidencePath)).to_pandas()
                # Filter evidence matching keywords or related to entity IDs (mocked here by keywords)
                
                # Mock: check if text contains keyword
                for kw in context.Keywords:
                    matches = df[df['Text'].str.contains(kw, case=False, na=False)]
                    for _, row in matches.iterrows():
                        context.RetrievedEvidence.append(EvidenceRetrieval(
                            EvidenceID=str(row.get('EvidenceID', '')),
                            PaperID=str(row.get('SourcePaperID', '')),
                            Text=str(row.get('Text', '')),
                            Confidence=float(row.get('ConfidenceScore', 0.8)),
                            Provenance="EvidenceEngine"
                        ))
        except Exception as e:
            context.Errors.append(f"Evidence retrieval failed: {e}")
        return context

class CitationAssemblyStage(QueryPipelineStage):
    def run(self, context: QueryContext) -> QueryContext:
        # Resolves PaperIDs from RetrievedEvidence against Citations
        return context

class AnswerAssemblyStage(QueryPipelineStage):
    def run(self, context: QueryContext) -> QueryContext:
        paper_ids = list(set([e.PaperID for e in context.RetrievedEvidence]))
        ev_ids = list(set([e.EvidenceID for e in context.RetrievedEvidence]))
        citations = [] # Would pull from Citations table
        
        if not context.RetrievedEvidence:
            markdown = "No evidence found to support an answer to this query."
        else:
            markdown = "Based on the verified evidence:\n\n"
            for e in context.RetrievedEvidence:
                markdown += f"- {e.Text} (Paper: {e.PaperID}, Evidence: {e.EvidenceID})\n"
                
        context.Answer = AnswerOutput(
            Query=context.QueryString,
            Intent=context.Intent,
            MarkdownAnswer=markdown,
            Citations=citations,
            EvidenceIDs=ev_ids,
            PaperIDs=paper_ids
        )
        return context

class ValidationStage(QueryPipelineStage):
    def run(self, context: QueryContext) -> QueryContext:
        if context.Answer and not context.Answer.EvidenceIDs and context.Intent != QueryIntent.UNKNOWN:
            context.Metrics["Validation"] = "Failed: Unsupported Answer"
        else:
            context.Metrics["Validation"] = "Passed"
        return context
