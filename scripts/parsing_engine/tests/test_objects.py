import pytest
from researchos.parsing_engine.objects import BoundingBox, ObjectType, Paragraph


def test_paragraph_instantiation():
    bbox = BoundingBox(x0=1.0, y0=2.0, x1=10.0, y1=20.0)
    para = Paragraph(
        ObjectID="OBJ-P1",
        PDF_ID="pdf123",
        PageNumber=1,
        BoundingBox=bbox,
        Confidence=0.99,
        ParserVersion=2,
        text="Sample text."
    )
    
    assert para.ObjectType == ObjectType.PARAGRAPH
    assert para.text == "Sample text."
    assert para.ParentID is None

def test_paragraph_confidence_bounds():
    with pytest.raises(ValueError):
        Paragraph(
            ObjectID="OBJ-P1",
            PDF_ID="pdf123",
            PageNumber=1,
            Confidence=1.5,
            ParserVersion=2,
            text="Invalid"
        )
