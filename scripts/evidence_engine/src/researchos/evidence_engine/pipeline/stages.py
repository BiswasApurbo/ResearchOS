import re
import uuid

from researchos.evidence_engine.pipeline.context import ExtractionContext
from researchos.evidence_engine.pipeline.interfaces import ExtractionStage
from researchos.parsing_engine.objects.claim_candidate import ClaimCandidate
from researchos.parsing_engine.objects.enums import EvidenceType, ObjectType
from researchos.parsing_engine.objects.evidence import Evidence


class ObjectLoaderStage(ExtractionStage):
    @property
    def stage_name(self) -> str: return "ObjectLoader"
    
    def run(self, context: ExtractionContext) -> ExtractionContext:
        try:
            import pyarrow.parquet as pq
            sm = context.Metrics.get("storage_manager")
            if not sm:
                raise ValueError("StorageManager not provided in context.Metrics")
                
            version = sm.version_manager.get_version_prefix()
            pdf_dir = sm.base_dir / f"{context.PDF_ID}_{version}"
            
            grouped = {}
            for obj_type in [ObjectType.SECTION.value, ObjectType.PARAGRAPH.value, ObjectType.SENTENCE.value]:
                pq_file = pdf_dir / f"{obj_type}.parquet"
                if pq_file.exists():
                    table = pq.read_table(pq_file)
                    df = table.to_pandas()
                    # We only strictly need some fields, but we should reinstantiate them
                    # Or just use them as dicts if the pipeline supports it?
                    # Let's instantiate them
                    objs = []
                    for _, row in df.iterrows():
                        kwargs = row.to_dict()
                        if "ObjectType" in kwargs:
                            del kwargs["ObjectType"]
                            
                        import json
                        if "Metadata" in kwargs and isinstance(kwargs["Metadata"], str):
                            try:
                                kwargs["Metadata"] = json.loads(kwargs["Metadata"])
                            except:
                                kwargs["Metadata"] = {}
                                
                        if "BoundingBox" in kwargs and isinstance(kwargs["BoundingBox"], str):
                            try:
                                kwargs["BoundingBox"] = json.loads(kwargs["BoundingBox"])
                            except:
                                kwargs["BoundingBox"] = None
                                
                        if obj_type == ObjectType.SECTION.value:
                            from researchos.parsing_engine.objects.section import (
                                Section,
                            )
                            objs.append(Section(**kwargs))
                        elif obj_type == ObjectType.PARAGRAPH.value:
                            from researchos.parsing_engine.objects.paragraph import (
                                Paragraph,
                            )
                            objs.append(Paragraph(**kwargs))
                        elif obj_type == ObjectType.SENTENCE.value:
                            from researchos.parsing_engine.objects.sentence import (
                                Sentence,
                            )
                            objs.append(Sentence(**kwargs))
                    grouped[obj_type] = objs
            
            context.ParsedObjects = grouped
            # print(f"DEBUG: Loaded {len(grouped.get(ObjectType.SENTENCE.value, []))} sentences.")
        except Exception as e:
            context.Errors.append(f"Stage {self.stage_name} crashed: {e}")
        return context

class SectionResolverStage(ExtractionStage):
    @property
    def stage_name(self) -> str: return "SectionResolver"
    
    def run(self, context: ExtractionContext) -> ExtractionContext:
        try:
            # Build parent-child map
            sections = context.ParsedObjects.get(ObjectType.SECTION.value, [])
            sec_dict = {s.ObjectID: s.title for s in sections}
            
            paragraphs = {p.ObjectID: p for p in context.ParsedObjects.get(ObjectType.PARAGRAPH.value, [])}
            sentences = context.ParsedObjects.get(ObjectType.SENTENCE.value, [])
            
            resolved_sentences = []
            for sent in sentences:
                sec_name = None
                p_id = sent.ParentID
                
                # Trace up to paragraph then section
                if p_id in paragraphs:
                    sec_id = paragraphs[p_id].ParentID
                    if sec_id in sec_dict:
                        sec_name = sec_dict[sec_id]
                elif p_id in sec_dict:
                    sec_name = sec_dict[p_id]
                    
                sent_dict = sent.model_dump()
                sent_dict["_resolved_section"] = sec_name
                resolved_sentences.append(sent_dict)
                
            context.Metrics["resolved_sentences"] = resolved_sentences
        except Exception as e:
            context.Errors.append(f"Stage {self.stage_name} crashed: {e}")
        return context

class EvidenceCandidateGeneratorStage(ExtractionStage):
    @property
    def stage_name(self) -> str: return "EvidenceCandidateGenerator"
    
    def run(self, context: ExtractionContext) -> ExtractionContext:
        try:
            resolved_sentences = context.Metrics.get("resolved_sentences", [])
            candidates = []
            
            # Simple heuristic filter for sentences that look like claims (e.g. length > 5 words)
            for sent in resolved_sentences:
                text = sent.get("text", "")
                if len(text.split()) > 5:
                    candidate = ClaimCandidate(
                        ObjectID=str(uuid.uuid4()),
                        SourceObjectID=sent["ObjectID"],
                        CandidateText=text,
                        ExtractionMethod="HeuristicFilter",
                        ExtractorVersion=context.ExtractorVersion,
                        Metadata={"SectionName": sent.get("_resolved_section")},
                        PDF_ID=sent.get("PDF_ID", context.PDF_ID),
                        PageNumber=sent.get("PageNumber", 1),
                        Confidence=sent.get("Confidence", 1.0),
                        ParserVersion=sent.get("ParserVersion", 1)
                    )
                    candidates.append(candidate)
                    
            context.ExtractedCandidates = candidates
        except Exception as e:
            context.Errors.append(f"Stage {self.stage_name} crashed: {e}")
        return context

class EvidenceClassifierStage(ExtractionStage):
    @property
    def stage_name(self) -> str: return "EvidenceClassifier"
    
    def run(self, context: ExtractionContext) -> ExtractionContext:
        try:
            classified = []
            
            patterns = {
                EvidenceType.CONTRIBUTION: re.compile(r'\b(we (propose|introduce|present|develop)|our contribution)\b', re.IGNORECASE),
                EvidenceType.METHOD: re.compile(r'\b(we (use|utilize|employ|apply)|method(ology)?)\b', re.IGNORECASE),
                EvidenceType.OBJECTIVE: re.compile(r'\b(aim|goal|objective|purpose)\b', re.IGNORECASE),
                EvidenceType.EXPERIMENTAL_RESULT: re.compile(r'\b(results? show|we achieved|outperforms)\b', re.IGNORECASE),
                EvidenceType.LIMITATION: re.compile(r'\b(limitations?|fails to|unable to|future work)\b', re.IGNORECASE),
                EvidenceType.DATASET: re.compile(r'\b(dataset|corpus|data set)\b', re.IGNORECASE)
            }
            
            for candidate in context.ExtractedCandidates:
                text = candidate.CandidateText
                sec = candidate.Metadata.get("SectionName", "").lower() if candidate.Metadata.get("SectionName") else ""
                
                detected_type = None
                
                # Check section heuristics first
                if "method" in sec:
                    detected_type = EvidenceType.METHOD
                elif "result" in sec:
                    detected_type = EvidenceType.EXPERIMENTAL_RESULT
                elif "conclusion" in sec:
                    detected_type = EvidenceType.CONCLUSION
                
                # Override with strong regex patterns
                for ev_type, pattern in patterns.items():
                    if pattern.search(text):
                        detected_type = ev_type
                        break
                        
                if detected_type:
                    candidate.Metadata["EvidenceType"] = detected_type
                    classified.append(candidate)
                    
            context.Metrics["classified_candidates"] = classified
        except Exception as e:
            context.Errors.append(f"Stage {self.stage_name} crashed: {e}")
        return context

class NormalizerStage(ExtractionStage):
    @property
    def stage_name(self) -> str: return "Normalizer"
    
    def run(self, context: ExtractionContext) -> ExtractionContext:
        try:
            classified = context.Metrics.get("classified_candidates", [])
            for candidate in classified:
                text = candidate.CandidateText
                text = re.sub(r'\s+', ' ', text).strip()
                candidate.Metadata["NormalizedValue"] = text
        except Exception as e:
            context.Errors.append(f"Stage {self.stage_name} crashed: {e}")
        return context

class ConfidenceScorerStage(ExtractionStage):
    @property
    def stage_name(self) -> str: return "ConfidenceScorer"
    
    def run(self, context: ExtractionContext) -> ExtractionContext:
        try:
            classified = context.Metrics.get("classified_candidates", [])
            for candidate in classified:
                # Naive deterministic score
                score = 0.8
                if candidate.Metadata.get("EvidenceType"):
                    score = 0.95
                candidate.Metadata["Confidence"] = score
        except Exception as e:
            context.Errors.append(f"Stage {self.stage_name} crashed: {e}")
        return context

class EvidenceBuilderStage(ExtractionStage):
    @property
    def stage_name(self) -> str: return "EvidenceBuilder"
    
    def run(self, context: ExtractionContext) -> ExtractionContext:
        try:
            classified = context.Metrics.get("classified_candidates", [])
            evidence_list = []
            
            # Find all sentences to get ParentID
            sentences = {s.ObjectID: s for s in context.ParsedObjects.get(ObjectType.SENTENCE.value, [])}
            
            for candidate in classified:
                ev_type = candidate.Metadata.get("EvidenceType")
                if not ev_type:
                    continue
                    
                src_obj_id = candidate.SourceObjectID
                parent_id = None
                if src_obj_id in sentences:
                    parent_id = sentences[src_obj_id].ParentID
                    
                ev = Evidence(
                    ObjectID=str(uuid.uuid4()),
                    SourceObjectID=src_obj_id,
                    SectionName=candidate.Metadata.get("SectionName"),
                    EvidenceType=ev_type,
                    EvidenceText=candidate.CandidateText,
                    NormalizedValue=candidate.Metadata.get("NormalizedValue"),
                    ExtractionMethod="RuleBased",
                    ExtractorVersion=context.ExtractorVersion,
                    ParentID=parent_id,
                    Confidence=candidate.Metadata.get("Confidence", 0.0),
                    PDF_ID=context.PDF_ID,
                    PageNumber=candidate.PageNumber,
                    ParserVersion=candidate.ParserVersion
                )
                evidence_list.append(ev)
                
            context.ExtractedEvidence = evidence_list
        except Exception as e:
            context.Errors.append(f"Stage {self.stage_name} crashed: {e}")
        return context

class ValidatorStage(ExtractionStage):
    @property
    def stage_name(self) -> str: return "Validator"
    
    def run(self, context: ExtractionContext) -> ExtractionContext:
        try:
            valid_evidence = []
            
            # Collect valid parents
            valid_parents = set()
            for obj_list in context.ParsedObjects.values():
                for obj in obj_list:
                    valid_parents.add(obj.ObjectID)
                    
            seen_texts = set()
            
            for ev in context.ExtractedEvidence:
                if ev.Confidence < 0.5:
                    context.Metrics.setdefault("validation_failures", []).append(f"Low confidence: {ev.ObjectID}")
                    continue
                if ev.ParentID not in valid_parents:
                    context.Metrics.setdefault("validation_failures", []).append(f"Broken parent chain: {ev.ObjectID}")
                    continue
                if ev.SourceObjectID not in valid_parents:
                    context.Metrics.setdefault("validation_failures", []).append(f"Broken source object: {ev.ObjectID}")
                    continue
                if ev.EvidenceText in seen_texts:
                    context.Metrics.setdefault("validation_failures", []).append(f"Duplicate evidence: {ev.ObjectID}")
                    continue
                    
                seen_texts.add(ev.EvidenceText)
                valid_evidence.append(ev)
                
            context.ExtractedEvidence = valid_evidence
        except Exception as e:
            context.Errors.append(f"Stage {self.stage_name} crashed: {e}")
        return context
