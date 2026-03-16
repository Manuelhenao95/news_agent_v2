import os
from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner
from google.genai import types

from agent.prompts import SHERLOCK_SYSTEM_PROMPT
from agent.tools_adk import web_search, arxiv_search, news_search
from config import settings
from memory import ResearchMemory

# ADK lee GOOGLE_API_KEY del entorno — asegurar que esté seteada
os.environ.setdefault("GOOGLE_API_KEY", settings.google_api_key)

_memory = ResearchMemory()


def _build_prompt_with_context(query: str, past_findings: list[dict]) -> str:
    """Enriquece la query con hallazgos previos relevantes."""
    if not past_findings:
        return query

    context_parts = []
    for f in past_findings:
        context_parts.append(
            f"[Investigación previa — {f['timestamp'][:10]} | similitud: {f['similarity']}]\n"
            f"Query original: {f['query']}\n"
            f"{f['content'][:800]}..."
        )

    context_block = "\n\n---\n\n".join(context_parts)
    return (
        f"{query}\n\n"
        f"=== CONTEXTO DE INVESTIGACIONES PREVIAS (no repetir, complementar) ===\n\n"
        f"{context_block}"
    )


def build_agent() -> Agent:
    return Agent(
        name="sherlock_ohms",
        model=settings.gemini_model,
        description="Investigador del estado del arte en IA.",
        instruction=SHERLOCK_SYSTEM_PROMPT,
        tools=[web_search, arxiv_search, news_search],
    )


def build_runner(agent: Agent) -> InMemoryRunner:
    return InMemoryRunner(
        agent=agent,
        app_name="news_agent_v2",
    )


async def run_query(query: str, session_id: str = "default") -> str:
    """Ejecuta una consulta, enriquece con memoria y guarda el hallazgo."""
    past_findings = _memory.retrieve_similar(query)
    enriched_query = _build_prompt_with_context(query, past_findings)

    agent = build_agent()
    runner = build_runner(agent)

    session = await runner.session_service.create_session(
        app_name="news_agent_v2",
        user_id="manuel",
        session_id=session_id,
    )

    content = types.Content(
        role="user",
        parts=[types.Part(text=enriched_query)],
    )

    response_text = ""
    async for event in runner.run_async(
        user_id="manuel",
        session_id=session.id,
        new_message=content,
    ):
        if event.is_final_response() and event.content:
            for part in event.content.parts:
                if part.text:
                    response_text += part.text

    if response_text:
        _memory.save(query=query, response=response_text)

    return response_text
