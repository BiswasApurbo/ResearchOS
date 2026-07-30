import asyncio

import aiohttp
import pytest
from aioresponses import aioresponses
from researchos.connector_layer.adapters.semanticscholar_adapter import (
    SemanticScholarAdapter,
)
from researchos.connector_layer.connectors.semanticscholar import (
    SemanticScholarConnector,
)
from researchos.connector_layer.exceptions import APIUnavailableError
from researchos.connector_layer.models import SearchContext


@pytest.fixture
def context():
    return SearchContext(query="differential privacy", max_results_per_source=2)

@pytest.fixture
def mock_aioresponse():
    with aioresponses() as m:
        yield m

@pytest.mark.asyncio
async def test_s2_happy_path_and_adapter(context, mock_aioresponse):
    conn = SemanticScholarConnector()
    adapter = SemanticScholarAdapter()
    
    mock_payload = {
        "data": [{"paperId": "xyz123", "title": "S2 Paper", "externalIds": {"DOI": "10.s2/123"}}],
        "next": 100,
        "total": 100
    }
    
    mock_aioresponse.get('https://api.semanticscholar.org/graph/v1/paper/search?fields=title,authors,year,venue,citationCount,abstract,externalIds,url&limit=100&offset=0&query=differential+privacy', payload=mock_payload)
    
    async with aiohttp.ClientSession() as session:
        source, raw = await conn.fetch(context, session)
        
    assert source == "SemanticScholar"
    assert len(raw) == 1
    
    records = adapter.parse(raw, "2023-01-01T00:00:00Z")
    assert len(records) == 1
    assert records[0].DOI == "10.s2/123"
    assert records[0].Title == "S2 Paper"
    assert records[0].Provenance_S2Id == "xyz123"

@pytest.mark.asyncio
async def test_s2_empty_response(context, mock_aioresponse):
    conn = SemanticScholarConnector()
    mock_aioresponse.get('https://api.semanticscholar.org/graph/v1/paper/search?fields=title,authors,year,venue,citationCount,abstract,externalIds,url&limit=100&offset=0&query=differential+privacy', payload={"data": []})
    
    async with aiohttp.ClientSession() as session:
        _, raw = await conn.fetch(context, session)
    assert len(raw) == 0

@pytest.mark.asyncio
async def test_s2_timeout(context, mock_aioresponse):
    conn = SemanticScholarConnector()
    mock_aioresponse.get('https://api.semanticscholar.org/graph/v1/paper/search?fields=title,authors,year,venue,citationCount,abstract,externalIds,url&limit=100&offset=0&query=differential+privacy', exception=asyncio.TimeoutError())
    
    with pytest.raises(APIUnavailableError):
        async with aiohttp.ClientSession() as session:
            await conn.fetch(context, session)

def test_s2_adapter_malformed():
    adapter = SemanticScholarAdapter()
    records = adapter.parse([{"malformed": "yes"}], "timestamp")
    assert len(records) == 1
    assert records[0].Provenance_S2Id == ""
