import httpx
from config import settings


async def search_web(query: str, num_results: int = 10) -> list[dict]:
    """Busca en la web usando SerpApi y retorna resultados orgánicos."""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            "https://serpapi.com/search",
            params={
                "q": query,
                "api_key": settings.serpapi_key,
                "num": num_results,
                "engine": "google",
            },
            timeout=30.0,
        )
        response.raise_for_status()
        data = response.json()

    results = []
    for item in data.get("organic_results", []):
        results.append({
            "title": item.get("title", ""),
            "url": item.get("link", ""),
            "snippet": item.get("snippet", ""),
            "source": "serpapi",
        })
    return results
