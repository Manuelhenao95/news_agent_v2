import pytest
import respx
import httpx

from tools.search import search_web


FAKE_RESPONSE = {
    "organic_results": [
        {"title": "AI Agents in 2025", "link": "https://example.com/1", "snippet": "Great progress"},
        {"title": "LLM Advances", "link": "https://example.com/2", "snippet": "More progress"},
    ]
}


@pytest.mark.asyncio
@respx.mock
async def test_search_web_returns_results():
    respx.get("https://serpapi.com/search").mock(
        return_value=httpx.Response(200, json=FAKE_RESPONSE)
    )

    results = await search_web("AI agents 2025", num_results=2)

    assert len(results) == 2
    assert results[0]["title"] == "AI Agents in 2025"
    assert results[0]["url"] == "https://example.com/1"
    assert results[0]["source"] == "serpapi"


@pytest.mark.asyncio
@respx.mock
async def test_search_web_empty_results():
    respx.get("https://serpapi.com/search").mock(
        return_value=httpx.Response(200, json={"organic_results": []})
    )

    results = await search_web("nonexistent topic xyz")

    assert results == []


@pytest.mark.asyncio
@respx.mock
async def test_search_web_raises_on_http_error():
    respx.get("https://serpapi.com/search").mock(
        return_value=httpx.Response(401, json={"error": "Invalid API key"})
    )

    with pytest.raises(httpx.HTTPStatusError):
        await search_web("test query")
