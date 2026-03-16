import httpx
from config import settings


NEWSAPI_URL = "https://newsapi.org/v2/everything"


async def search_news(query: str, max_results: int = 10) -> list[dict]:
    """Busca noticias tech recientes usando NewsAPI."""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            NEWSAPI_URL,
            params={
                "q": query,
                "apiKey": settings.newsapi_key,
                "pageSize": max_results,
                "language": "en",
                "sortBy": "relevancy",
            },
            timeout=30.0,
        )
        response.raise_for_status()
        data = response.json()

    articles = []
    for article in data.get("articles", []):
        articles.append({
            "title": article.get("title", ""),
            "url": article.get("url", ""),
            "snippet": article.get("description", ""),
            "published": article.get("publishedAt", "")[:10],
            "source": article.get("source", {}).get("name", "newsapi"),
        })
    return articles
