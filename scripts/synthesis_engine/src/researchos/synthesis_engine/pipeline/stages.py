import pyarrow.parquet as pq
from researchos.synthesis_engine.pipeline.context import SynthesisContext
from researchos.synthesis_engine.pipeline.interfaces import SynthesisPipelineStage
from researchos.synthesis_engine.synthesis.models import (
    ComparisonTableRecord,
    ConsensusRecord,
    EvidenceChainRecord,
    ResearchNarrativeBlock,
    SynthesisSection,
)


class LoadEvidenceStage(SynthesisPipelineStage):
    def run(self, context: SynthesisContext) -> SynthesisContext:
        try:
            # Load Evidence
            for p in context.EvidenceParquetPaths:
                if p.exists():
                    df = pq.read_table(str(p)).to_pandas()
                    for _, row in df.iterrows():
                        ev = row.to_dict()
                        if isinstance(ev.get("SourceEvidenceIDs"), str):
                            try:
                                import ast
                                ev["SourceEvidenceIDs"] = ast.literal_eval(ev["SourceEvidenceIDs"])
                            except:
                                ev["SourceEvidenceIDs"] = []
                        context.RawEvidence.append(ev)
                        context.EvidenceMap[ev["ObjectID"]] = ev
            
            # Load Entities
            if context.EntityParquetPath and context.EntityParquetPath.exists():
                df = pq.read_table(str(context.EntityParquetPath)).to_pandas()
                for _, row in df.iterrows():
                    ent = row.to_dict()
                    if isinstance(ent.get("SourceEvidenceIDs"), str):
                        try:
                            import ast
                            ent["SourceEvidenceIDs"] = ast.literal_eval(ent["SourceEvidenceIDs"])
                        except:
                            ent["SourceEvidenceIDs"] = []
                    context.RawEntities.append(ent)
                    context.EntityMap[ent["ObjectID"]] = ent
                    
            # Load Graph
            if context.GraphEdgesPath and context.GraphEdgesPath.exists():
                df = pq.read_table(str(context.GraphEdgesPath)).to_pandas()
                context.RawGraphEdges = df.to_dict("records")
                
            # Load Taxonomy
            if context.TaxonomyNodesPath and context.TaxonomyNodesPath.exists():
                df = pq.read_table(str(context.TaxonomyNodesPath)).to_pandas()
                context.RawTaxonomyNodes = df.to_dict("records")
                
            # Load Contradictions
            if context.ContradictionPath and context.ContradictionPath.exists():
                df = pq.read_table(str(context.ContradictionPath)).to_pandas()
                context.RawContradictions = df.to_dict("records")
                
            # Load Gaps
            if context.GapPath and context.GapPath.exists():
                df = pq.read_table(str(context.GapPath)).to_pandas()
                for _, row in df.iterrows():
                    gap = row.to_dict()
                    if isinstance(gap.get("EvidenceIDs"), str):
                        try:
                            import ast
                            gap["EvidenceIDs"] = ast.literal_eval(gap["EvidenceIDs"])
                        except:
                            gap["EvidenceIDs"] = []
                    context.RawGaps.append(gap)
                
        except Exception as e:
            context.Errors.append(f"LoadEvidenceStage Failed: {e!s}")
        return context

class ThemeGroupingStage(SynthesisPipelineStage):
    def run(self, context: SynthesisContext) -> SynthesisContext:
        # Group Canonical Entities by their assigned Taxonomy Node Names (Themes)
        # Assuming Taxonomy nodes link Canonical Entity IDs to Node Names.
        # If no explicit links exist, we group Entities by EntityType as a fallback.
        theme_map = {}
        for ent in context.RawEntities:
            # Simple fallback grouping by type
            theme = str(ent.get("EntityType", "General"))
            theme_map.setdefault(theme, []).append(ent)
            
        context.ThemeMap = theme_map
        return context

class ConsensusStage(SynthesisPipelineStage):
    def run(self, context: SynthesisContext) -> SynthesisContext:
        for theme, entities in context.ThemeMap.items():
            if not entities:
                continue
                
            # Very simplistic consensus generation based on OccurrenceCount
            total_occurrences = sum(ent.get("OccurrenceCount", 1) for ent in entities)
            if total_occurrences > 5:
                # Find the most occurring entity in this theme
                top_entity = max(entities, key=lambda x: x.get("OccurrenceCount", 0))
                count = top_entity.get("OccurrenceCount", 1)
                
                rec = ConsensusRecord(
                    ThemeName=theme,
                    Statement=f"High consensus around {top_entity.get('CanonicalName', 'Unknown')}",
                    SupportingCount=count,
                    ContradictingCount=0,
                    Confidence="High",
                    SourceEvidenceIDs=top_entity.get("SourceEvidenceIDs", [])
                )
                context.ConsensusRecords.append(rec)
                
        return context

class ContradictionMergeStage(SynthesisPipelineStage):
    def run(self, context: SynthesisContext) -> SynthesisContext:
        # Map Contradiction records into Consensus records if relevant
        for conflict in context.RawContradictions:
            # Assuming Contradiction outputs conflict records
            rec = ConsensusRecord(
                ThemeName="Conflict Analysis",
                Statement=f"Conflict detected: {conflict.get('Description', 'Disagreement')}",
                SupportingCount=0,
                ContradictingCount=len(conflict.get("EvidenceIDs", [])),
                Confidence="Conflicted",
                SourceEvidenceIDs=conflict.get("EvidenceIDs", [])
            )
            context.ConsensusRecords.append(rec)
        return context

class GapIntegrationStage(SynthesisPipelineStage):
    def run(self, context: SynthesisContext) -> SynthesisContext:
        # Gaps can be converted directly into future work narratives
        for gap in context.RawGaps:
            rec = SynthesisSection(
                ThemeName="Research Gaps",
                Problem=[gap.get("Description", "Unexplored area")],
                FutureDirections=[gap.get("Opportunity", "Needs more research")],
                SourceEvidenceIDs=gap.get("EvidenceIDs", [])
            )
            context.SynthesisSections.append(rec)
        return context

class ComparisonBuilderStage(SynthesisPipelineStage):
    def run(self, context: SynthesisContext) -> SynthesisContext:
        # Iterate over themes that look like evaluation/datasets to build matrices
        for theme, entities in context.ThemeMap.items():
            for ent in entities:
                if ent.get("EntityType") in ["Dataset", "Model", "Metric"]:
                    rec = ComparisonTableRecord(
                        ThemeName=theme,
                        PaperID=ent.get("FirstSeenPDF", "unknown"),
                        Dataset=ent.get("CanonicalName", "") if ent.get("EntityType") == "Dataset" else "N/A",
                        Model=ent.get("CanonicalName", "") if ent.get("EntityType") == "Model" else "N/A",
                        Accuracy="Reported",
                        Limitations="N/A",
                        SourceEvidenceIDs=ent.get("SourceEvidenceIDs", [])
                    )
                    context.ComparisonTables.append(rec)
        return context

class NarrativeBuilderStage(SynthesisPipelineStage):
    def run(self, context: SynthesisContext) -> SynthesisContext:
        idx = 0
        for theme, entities in context.ThemeMap.items():
            entity_names = [e.get("CanonicalName", "") for e in entities[:5]]
            summary = f"Research in {theme} involves {len(entities)} key entities, including: {', '.join(entity_names)}."
            all_ev_ids = []
            for e in entities:
                all_ev_ids.extend(e.get("SourceEvidenceIDs", []))
                
            block = ResearchNarrativeBlock(
                OrderIndex=idx,
                ThemeName=theme,
                ParagraphText=summary,
                SourceEvidenceIDs=list(set(all_ev_ids))
            )
            context.ResearchNarratives.append(block)
            idx += 1
            
        for consensus in context.ConsensusRecords:
            block = ResearchNarrativeBlock(
                OrderIndex=idx,
                ThemeName=consensus.ThemeName,
                ParagraphText=consensus.Statement,
                SourceEvidenceIDs=consensus.SourceEvidenceIDs
            )
            context.ResearchNarratives.append(block)
            idx += 1
            
        return context

class EvidenceChainStage(SynthesisPipelineStage):
    def run(self, context: SynthesisContext) -> SynthesisContext:
        # Connect everything in a flat chain array
        def build_chains(objects, obj_type):
            for obj in objects:
                # Resolve PDF ID from Evidence
                for ev_id in obj.SourceEvidenceIDs:
                    ev = context.EvidenceMap.get(ev_id, {})
                    pdf_id = ev.get("PDF_ID", "unknown")
                    chain = EvidenceChainRecord(
                        GeneratedObjectID=obj.ObjectID,
                        GeneratedObjectType=obj_type,
                        PaperID=pdf_id,
                        EvidenceID=ev_id,
                        CanonicalEntityID=None # To be resolved if needed
                    )
                    context.EvidenceChains.append(chain)
                    
        build_chains(context.SynthesisSections, "SynthesisSection")
        build_chains(context.ConsensusRecords, "Consensus")
        build_chains(context.ComparisonTables, "ComparisonTable")
        build_chains(context.ResearchNarratives, "Narrative")
        
        return context

class ValidationStage(SynthesisPipelineStage):
    def run(self, context: SynthesisContext) -> SynthesisContext:
        failures = 0
        for chain in context.EvidenceChains:
            if chain.EvidenceID not in context.EvidenceMap:
                failures += 1
                
        context.Metrics["validation_failures"] = failures
        if failures > 0:
            context.Errors.append(f"Validation failed: {failures} records contain hallucinated EvidenceIDs.")
        return context
