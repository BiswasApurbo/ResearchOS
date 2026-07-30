import asyncio

import aiohttp
import pytest
from aioresponses import aioresponses
from researchos.connector_layer.adapters.crossref_adapter import CrossrefAdapter
from researchos.connector_layer.connectors.crossref import CrossrefConnector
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
async def test_crossref_happy_path_and_adapter(context, mock_aioresponse):
    conn = CrossrefConnector()
    adapter = CrossrefAdapter()
    
    mock_payload = {
        "message": {
            "items": [{"DOI": "10.123/456", "title": ["Test Paper"], "URL": "http://x"}],
            "next-cursor": None
        }
    }
    
    mock_aioresponse.get('https://api.crossref.org/works?cursor=*&query=differential+privacy&rows=100', payload=mock_payload)
    
    async with aiohttp.ClientSession() as session:
        source, raw = await conn.fetch(context, session)
        
    assert source == "Crossref"
    assert len(raw) == 1
    
    records = adapter.parse(raw, "2023-01-01T00:00:00Z")
    assert len(records) == 1
    assert records[0].DOI == "10.123/456"
    assert records[0].Title == "Test Paper"
    assert records[0].Provenance_Connector == "CrossrefConnector"

@pytest.mark.asyncio
async def test_crossref_empty_response(context, mock_aioresponse):
    conn = CrossrefConnector()
    mock_aioresponse.get('https://api.crossref.org/works?cursor=*&query=differential+privacy&rows=100', payload={"message": {"items": []}})
    
    async with aiohttp.ClientSession() as session:
        _, raw = await conn.fetch(context, session)
    assert len(raw) == 0

@pytest.mark.asyncio
async def test_crossref_timeout(context, mock_aioresponse):
    conn = CrossrefConnector()
    mock_aioresponse.get('https://api.crossref.org/works?cursor=*&query=differential+privacy&rows=100', exception=asyncio.TimeoutError())
    
    with pytest.raises(APIUnavailableError):
        async with aiohttp.ClientSession() as session:
            await conn.fetch(context, session)

@pytest.mark.asyncio
async def test_crossref_rate_limit(context, mock_aioresponse):
    conn = CrossrefConnector()
    mock_aioresponse.get('https://api.crossref.org/works?cursor=*&query=differential+privacy&rows=100', status=429)
    mock_aioresponse.get('https://api.crossref.org/works?cursor=*&query=differential+privacy&rows=100', status=429)
    mock_aioresponse.get('https://api.crossref.org/works?cursor=*&query=differential+privacy&rows=100', payload={"message": {"items": []}})
    
    async with aiohttp.ClientSession() as session:
        _, raw = await conn.fetch(context, session)
    assert len(raw) == 0

def test_crossref_adapter_malformed():
    adapter = CrossrefAdapter()
    records = adapter.parse([{"malformed": "yes", "DOI": None}], "timestamp")
    assert len(records) == 1
    assert records[0].Title == ""
    assert records[0].DOI == ""
