import pytest
import respx
import httpx

from tools.news import search_news, NEWSAPI_URL


FAKE_RESPONSE = {
    "articles": [
        {
            "title": "OpenAI releases GPT-5",
            "url": "https://techcrunch.com/1",
            "description": "Major AI release",
            "publishedAt": "2025-03-10T12:00:00Z",
            "source": {"name": "TechCrunch"},
        },
        {
            "title": "Google DeepMind new model",
            "url": "https://techcrunch.com/2",
            "description": "Another release",
            "publishedAt": "2025-03-09T08:00:00Z",
            "source": {"name": "Wired"},
        },
    ]
}


@pytest.mark.asyncio
@respx.mock
async def test_search_news_returns_articles():
    respx.get(NEWSAPI_URL).mock(
        return_value=httpx.Response(200, json=FAKE_RESPONSE)
    )

    articles = await search_news("artificial intelligence", max_results=2)

    assert len(articles) == 2
    assert articles[0]["title"] == "OpenAI releases GPT-5"
    assert articles[0]["published"] == "2025-03-10"
    assert articles[0]["source"] == "TechCrunch"


@pytest.mark.asyncio
@respx.mock
async def test_search_news_empty_results():
    respx.get(NEWSAPI_URL).mock(
        return_value=httpx.Response(200, json={"articles": []})
    )

    articles = await search_news("xyznonexistent")

    assert articles == []


@pytest.mark.asyncio
@respx.mock
async def test_search_news_raises_on_http_error():
    respx.get(NEWSAPI_URL).mock(
        return_value=httpx.Response(429, json={"message": "Rate limit exceeded"})
    )

    with pytest.raises(httpx.HTTPStatusError):
        await search_news("test")
