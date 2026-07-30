import asyncio

import aiohttp
import pytest
from aioresponses import aioresponses
from researchos.connector_layer.adapters.arxiv_adapter import ArxivAdapter
from researchos.connector_layer.connectors.arxiv import ArxivConnector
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
async def test_arxiv_happy_path_and_adapter(context, mock_aioresponse):
    conn = ArxivConnector()
    adapter = ArxivAdapter()
    
    mock_xml = """<?xml version="1.0" encoding="UTF-8"?>
    <feed xmlns="http://www.w3.org/2005/Atom">
      <entry>
        <id>http://arxiv.org/abs/1234.5678</id>
        <title>Arxiv Test Paper</title>
        <summary>This is a test.</summary>
        <published>2023-01-01T00:00:00Z</published>
        <author><name>Alice Smith</name></author>
      </entry>
    </feed>
    """
    
    mock_aioresponse.get('http://export.arxiv.org/api/query?max_results=100&search_query=all:differential+privacy&start=0', body=mock_xml)
    
    async with aiohttp.ClientSession() as session:
        source, raw = await conn.fetch(context, session)
        
    assert source == "arXiv"
    assert len(raw) == 1
    
    records = adapter.parse(raw, "2023-01-01T00:00:00Z")
    assert len(records) == 1
    assert records[0].Title == "Arxiv Test Paper"
    assert records[0].Year == "2023"
    assert records[0].Provenance_ArxivId == "http://arxiv.org/abs/1234.5678"

@pytest.mark.asyncio
async def test_arxiv_empty_response(context, mock_aioresponse):
    conn = ArxivConnector()
    mock_xml = '<?xml version="1.0" encoding="UTF-8"?><feed xmlns="http://www.w3.org/2005/Atom"></feed>'
    mock_aioresponse.get('http://export.arxiv.org/api/query?max_results=100&search_query=all:differential+privacy&start=0', body=mock_xml)
    
    async with aiohttp.ClientSession() as session:
        _, raw = await conn.fetch(context, session)
    assert len(raw) == 0

@pytest.mark.asyncio
async def test_arxiv_timeout(context, mock_aioresponse):
    conn = ArxivConnector()
    mock_aioresponse.get('http://export.arxiv.org/api/query?max_results=100&search_query=all:differential+privacy&start=0', exception=asyncio.TimeoutError())
    
    with pytest.raises(APIUnavailableError):
        async with aiohttp.ClientSession() as session:
            await conn.fetch(context, session)

def test_arxiv_adapter_malformed():
    adapter = ArxivAdapter()
    records = adapter.parse(["<malformed><xml>"], "timestamp")
    assert len(records) == 0
