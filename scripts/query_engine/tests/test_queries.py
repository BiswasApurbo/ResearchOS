from researchos.query_engine.pipeline.context import QueryContext
from researchos.query_engine.pipeline.stages import QueryParserStage
from researchos.query_engine.query.models import QueryIntent


def test_query_intent_parser():
    stage = QueryParserStage()
    
    # Dataset intent
    c1 = QueryContext(QueryString="Which datasets are paired with EfficientNet?")
    c1 = stage.run(c1)
    assert c1.Intent == QueryIntent.DATASET
    assert "efficientnet?" in c1.Keywords
    
    # Method intent
    c2 = QueryContext(QueryString="Which papers use GraphSAGE?")
    c2 = stage.run(c2)
    assert c2.Intent == QueryIntent.METHOD
    assert "graphsage?" in c2.Keywords
    
    # Contradiction intent
    c3 = QueryContext(QueryString="What contradictions exist regarding Vision Transformers?")
    c3 = stage.run(c3)
    assert c3.Intent == QueryIntent.CONTRADICTION
    assert "vision" in c3.Keywords
