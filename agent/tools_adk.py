"""Tools async compatibles con ADK."""
from tools import search_web, search_arxiv, search_news


async def web_search(query: str, num_results: int = 10) -> list[dict]:
    """Busca en la web usando Google via SerpApi.

    Args:
        query: Término de búsqueda.
        num_results: Número de resultados a retornar (default 10).

    Returns:
        Lista de resultados con title, url, snippet, source.
    """
    return await search_web(query, num_results)


async def arxiv_search(query: str, max_results: int = 10) -> list[dict]:
    """Busca papers académicos en arXiv.

    Args:
        query: Término de búsqueda.
        max_results: Número máximo de papers (default 10).

    Returns:
        Lista de papers con title, authors, summary, url, published, source.
    """
    return await search_arxiv(query, max_results)


async def news_search(query: str, max_results: int = 10) -> list[dict]:
    """Busca noticias tech recientes en NewsAPI.

    Args:
        query: Término de búsqueda.
        max_results: Número máximo de noticias (default 10).

    Returns:
        Lista de noticias con title, url, snippet, published, source.
    """
    return await search_news(query, max_results)
