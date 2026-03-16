import pytest
import respx
import httpx

from tools.arxiv import search_arxiv


FAKE_ARXIV_XML = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <entry>
    <title>Advances in Large Language Models</title>
    <summary>This paper presents advances in LLMs for reasoning tasks.</summary>
    <published>2025-01-15T00:00:00Z</published>
    <link type="text/html" href="https://arxiv.org/abs/2501.00001"/>
    <author><name>Alice Smith</name></author>
    <author><name>Bob Jones</name></author>
  </entry>
  <entry>
    <title>Neural Symbolic AI Survey</title>
    <summary>A comprehensive survey of neuro-symbolic approaches.</summary>
    <published>2025-02-10T00:00:00Z</published>
    <link type="text/html" href="https://arxiv.org/abs/2502.00002"/>
    <author><name>Carol White</name></author>
  </entry>
</feed>"""


@pytest.mark.asyncio
@respx.mock
async def test_search_arxiv_returns_papers():
    respx.get("https://export.arxiv.org/api/query").mock(
        return_value=httpx.Response(200, text=FAKE_ARXIV_XML)
    )

    papers = await search_arxiv("large language models", max_results=2)

    assert len(papers) == 2
    assert papers[0]["title"] == "Advances in Large Language Models"
    assert papers[0]["published"] == "2025-01-15"
    assert papers[0]["source"] == "arxiv"
    assert "Alice Smith" in papers[0]["authors"]


@pytest.mark.asyncio
@respx.mock
async def test_search_arxiv_empty_feed():
    empty_xml = """<?xml version="1.0" encoding="UTF-8"?>
    <feed xmlns="http://www.w3.org/2005/Atom"></feed>"""

    respx.get("https://export.arxiv.org/api/query").mock(
        return_value=httpx.Response(200, text=empty_xml)
    )

    papers = await search_arxiv("nonexistent xyz123")

    assert papers == []


@pytest.mark.asyncio
@respx.mock
async def test_search_arxiv_raises_on_http_error():
    respx.get("https://export.arxiv.org/api/query").mock(
        return_value=httpx.Response(503)
    )

    with pytest.raises(httpx.HTTPStatusError):
        await search_arxiv("test")
