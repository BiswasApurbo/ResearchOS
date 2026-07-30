import re
import uuid

import fitz
from researchos.parsing_engine.objects import (
    BoundingBox,
    Document,
    Page,
    Paragraph,
    Reference,
    Section,
    Sentence,
)

from .context import ParseContext
from .stage import PipelineStage


class BaseDummyStage(PipelineStage):
    @property
    def version(self) -> int: return 1
    @property
    def supported_inputs(self) -> list[str]: return ["PDF"]
    @property
    def produced_outputs(self) -> list[str]: return ["Context"]
    def validate(self, context: ParseContext) -> bool: return True

class IntegrityCheckStage(BaseDummyStage):
    @property
    def stage_name(self) -> str: return "IntegrityCheck"
    def run(self, context: ParseContext) -> ParseContext:
        if not context.InputPath.exists():
            context.add_error(f"Input file not found: {context.InputPath}")
        else:
            try:
                doc = fitz.open(context.InputPath)
                if doc.page_count == 0:
                    context.add_error("PDF has 0 pages")
                doc.close()
            except Exception as e:
                context.add_error(f"Invalid PDF: {e}")
        context.Flags["integrity_passed"] = len(context.Errors) == 0
        return context

class DocumentClassificationStage(BaseDummyStage):
    @property
    def stage_name(self) -> str: return "DocumentClassification"
    def run(self, context: ParseContext) -> ParseContext:
        doc = fitz.open(context.InputPath)
        context.Metrics["page_count"] = doc.page_count
        context.Metrics["layout_type"] = "double_column" # Assumed default for academic
        context.Metrics["fitz_metadata"] = doc.metadata
        doc.close()
        return context

class LayoutDetectionStage(BaseDummyStage):
    @property
    def stage_name(self) -> str: return "LayoutDetection"
    def run(self, context: ParseContext) -> ParseContext:
        doc = fitz.open(context.InputPath)
        pages_data = []
        for page_num in range(doc.page_count):
            page = doc[page_num]
            # sort=True tells PyMuPDF to attempt reading order sort, respecting columns
            blocks = page.get_text("blocks", sort=True)
            pages_data.append({
                "page_num": page_num + 1,
                "width": page.rect.width,
                "height": page.rect.height,
                "blocks": blocks
            })
        context.Metrics["pages_data"] = pages_data
        doc.close()
        return context

class StructureRecoveryStage(BaseDummyStage):
    @property
    def stage_name(self) -> str: return "StructureRecovery"
    def run(self, context: ParseContext) -> ParseContext:
        # Not heavily needed as fitz 'blocks' does column layout natively.
        return context

class ReadingOrderStage(BaseDummyStage):
    @property
    def stage_name(self) -> str: return "ReadingOrder"
    def run(self, context: ParseContext) -> ParseContext:
        # Blocks are already sorted by PyMuPDF get_text(sort=True)
        # We just flatten them into a linear reading order in context
        ordered_blocks = []
        for page_data in context.Metrics.get("pages_data", []):
            page_num = page_data["page_num"]
            for b in page_data["blocks"]:
                # b = (x0, y0, x1, y1, "text", block_no, block_type)
                # block_type 0 is text, 1 is image
                if b[6] == 0:
                    text = b[4].strip()
                    if text:
                        # Clean up soft hyphens at end of lines
                        text = re.sub(r'-\n\s*', '', text)
                        text = text.replace('\n', ' ')
                        ordered_blocks.append({
                            "page_num": page_num,
                            "bbox": (b[0], b[1], b[2], b[3]),
                            "text": text
                        })
        context.Metrics["ordered_blocks"] = ordered_blocks
        return context

class MetadataExtractionStage(BaseDummyStage):
    @property
    def stage_name(self) -> str: return "MetadataExtraction"
    def run(self, context: ParseContext) -> ParseContext:
        fitz_meta = context.Metrics.get("fitz_metadata", {})
        context.Metrics["title"] = fitz_meta.get("title", "") or "Unknown Title"
        context.Metrics["doi"] = ""
        return context

class TextExtractionStage(BaseDummyStage):
    @property
    def stage_name(self) -> str: return "TextExtraction"
    def run(self, context: ParseContext) -> ParseContext:
        import nltk
        # Split blocks into sentences
        ordered_blocks = context.Metrics.get("ordered_blocks", [])
        for block in ordered_blocks:
            text = block["text"]
            try:
                sentences = nltk.tokenize.sent_tokenize(text)
            except LookupError:
                import re
                sentences = re.split(r'(?<=[.!?])\s+(?=[A-Z0-9])', text)
            block["sentences"] = sentences
        return context

class SectionDetectionStage(BaseDummyStage):
    @property
    def stage_name(self) -> str: return "SectionDetection"
    def run(self, context: ParseContext) -> ParseContext:
        section_pattern = re.compile(
            r'^(?:(?:[IVXLCDM]+|[0-9]+(?:\.[0-9]+)*)\.?\s*)?(abstract|introduction|background|related works?|methods?|methodology|materials|results|discussion|conclusions?|future works?|acknowledgements?|references?)$',
            re.IGNORECASE
        )
        
        current_section = None
        current_section_level = 1
        
        for block in context.Metrics.get("ordered_blocks", []):
            text = block["text"].strip()
            # Check if block is just a section header
            is_header = False
            match = section_pattern.match(text)
            if match and len(text.split()) < 10: # Ensure it's not a full paragraph that accidentally matched (unlikely with ^$)
                current_section = text.title()
                is_header = True
            
            if is_header:
                block["is_header"] = True
                block["section"] = current_section
            else:
                block["is_header"] = False
                block["section"] = current_section
                
        return context

class ObjectConstructionStage(BaseDummyStage):
    @property
    def stage_name(self) -> str: return "ObjectConstruction"
    def run(self, context: ParseContext) -> ParseContext:
        pdf_id = context.PDF_ID
        version = context.ParserVersion
        
        doc_id = str(uuid.uuid4())
        doc = Document(
            ObjectID=doc_id, PDF_ID=pdf_id, PageNumber=0,
            ParserVersion=version, Confidence=1.0,
            title=context.Metrics.get("title", "")
        )
        context.IntermediateObjects.append(doc)
        
        # Pages
        page_id_map = {}
        for p in context.Metrics.get("pages_data", []):
            p_id = str(uuid.uuid4())
            page_id_map[p["page_num"]] = p_id
            page = Page(
                ObjectID=p_id, ParentID=doc_id, PDF_ID=pdf_id, 
                PageNumber=p["page_num"], ParserVersion=version, 
                Confidence=1.0, width=p["width"], height=p["height"]
            )
            context.IntermediateObjects.append(page)
            
        # Sections and Paragraphs
        active_section_id = None
        active_section_name = None
        
        for block in context.Metrics.get("ordered_blocks", []):
            page_num = block["page_num"]
            parent_page = page_id_map[page_num]
            bbox = BoundingBox(x0=block["bbox"][0], y0=block["bbox"][1], x1=block["bbox"][2], y1=block["bbox"][3])
            
            if block.get("is_header"):
                active_section_name = block["section"]
                active_section_id = str(uuid.uuid4())
                sec = Section(
                    ObjectID=active_section_id, ParentID=doc_id, PDF_ID=pdf_id,
                    PageNumber=page_num, BoundingBox=bbox, ParserVersion=version,
                    Confidence=1.0, title=active_section_name
                )
                context.IntermediateObjects.append(sec)
                continue
                
            # Content block
            # If we are in "References", create Reference objects instead of Paragraphs
            is_ref = active_section_name and "Reference" in active_section_name
            
            block_id = str(uuid.uuid4())
            parent_id = active_section_id if active_section_id else doc_id
            
            if is_ref:
                import re
                refs = re.split(r'(?=\[\d+\]\s)', block["text"])
                refs = [r.strip() for r in refs if r.strip()]
                for r_text in refs:
                    ref_id = str(uuid.uuid4())
                    ref = Reference(
                        ObjectID=ref_id, ParentID=parent_id, PDF_ID=pdf_id,
                        PageNumber=page_num, BoundingBox=bbox, ParserVersion=version,
                        Confidence=0.9, raw_text=r_text
                    )
                    context.IntermediateObjects.append(ref)
            else:
                para = Paragraph(
                    ObjectID=block_id, ParentID=parent_id, PDF_ID=pdf_id,
                    PageNumber=page_num, BoundingBox=bbox, ParserVersion=version,
                    Confidence=0.9, text=block["text"]
                )
                context.IntermediateObjects.append(para)
                
                # Sentences
                for i, s_text in enumerate(block.get("sentences", [])):
                    if not s_text.strip():
                        continue
                    sent_id = str(uuid.uuid4())
                    sent = Sentence(
                        ObjectID=sent_id, ParentID=block_id, PDF_ID=pdf_id,
                        PageNumber=page_num, BoundingBox=bbox, ParserVersion=version,
                        Confidence=0.8, text=s_text.strip(), order_index=i
                    )
                    context.IntermediateObjects.append(sent)
                    
        return context

class ConfidenceScoringStage(BaseDummyStage):
    @property
    def stage_name(self) -> str: return "ConfidenceScoring"
    def run(self, context: ParseContext) -> ParseContext:
        # Confidence already assigned during construction phase based on object type
        context.Confidence = 0.95
        return context
