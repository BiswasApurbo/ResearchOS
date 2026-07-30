import aiohttp
import pytest
from aioresponses import aioresponses
from researchos.connector_layer.connectors.openalex import OpenAlexConnector
from researchos.connector_layer.exceptions import APIUnavailableError
from researchos.connector_layer.models import SearchContext


@pytest.fixture
def mock_openalex_response():
    return {
        "meta": {"count": 1, "next_cursor": None},
        "results": [
            {
                "id": "https://openalex.org/W123",
                "doi": "https://doi.org/10.123/abc",
                "title": "Test Paper",
                "publication_year": 2026,
                "authorships": [
                    {"author": {"display_name": "Alice Smith"}}
                ],
                "primary_location": {
                    "source": {
                        "display_name": "Test Journal",
                        "host_organization_name": "Test Publisher"
                    }
                },
                "cited_by_count": 42,
                "abstract_inverted_index": {"This": [0], "is": [1], "test": [2]}
            }
        ]
    }

@pytest.mark.asyncio
async def test_openalex_fetch_success(mock_openalex_response):
    context = SearchContext(query="Differential Privacy", max_results_per_source=10)
    connector = OpenAlexConnector()
    
    with aioresponses() as m:
        m.get('https://api.openalex.org/works?cursor=*&per-page=200&search=Differential+Privacy', payload=mock_openalex_response)
        
        async with aiohttp.ClientSession() as session:
            records = await connector.fetch(context, session)
            
            assert len(records) == 1
            assert records[0].Title == "Test Paper"
            assert records[0].Authors == "Alice Smith"
            assert records[0].Year == "2026"
            assert records[0].Venue == "Test Journal"
            assert records[0].Publisher == "Test Publisher"
            assert records[0].CitationCount == 42
            assert records[0].Abstract == "This is test"
            assert records[0].DatabaseSource == "OpenAlex"
            assert records[0].GlobalID.startswith("PPR-")
            assert "id" in records[0].source_payload

@pytest.mark.asyncio
async def test_openalex_retry_and_timeout():
    context = SearchContext(query="Timeout Test")
    connector = OpenAlexConnector()
    
    with aioresponses() as m:
        # Fail 3 times with 503
        url = 'https://api.openalex.org/works?cursor=*&per-page=200&search=Timeout+Test'
        m.get(url, status=503)
        m.get(url, status=503)
        m.get(url, status=503)
        
        async with aiohttp.ClientSession() as session:
            with pytest.raises(APIUnavailableError):
                await connector.fetch(context, session)

@pytest.mark.asyncio
async def test_openalex_empty_results():
    context = SearchContext(query="Empty Test")
    connector = OpenAlexConnector()
    
    with aioresponses() as m:
        m.get('https://api.openalex.org/works?cursor=*&per-page=200&search=Empty+Test', payload={"meta": {}, "results": []})
        
        async with aiohttp.ClientSession() as session:
            records = await connector.fetch(context, session)
            assert len(records) == 0
