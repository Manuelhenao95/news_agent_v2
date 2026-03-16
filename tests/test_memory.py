import pytest
import uuid
import chromadb
from chromadb import EmbeddingFunction, Documents, Embeddings

from memory.store import ResearchMemory


FAKE_EMBEDDING = [0.1] * 768


class FakeEmbeddingFunction(EmbeddingFunction):
    """Embedding function falsa para tests — sin llamadas a Google API."""

    def __init__(self) -> None:
        pass

    def __call__(self, input: Documents) -> Embeddings:
        return [FAKE_EMBEDDING for _ in input]

    def name(self) -> str:
        return "fake"


@pytest.fixture
def mem() -> ResearchMemory:
    """ResearchMemory aislada por test: cliente in-memory + colección única."""
    instance = ResearchMemory.__new__(ResearchMemory)
    instance._client = chromadb.EphemeralClient()
    instance._embedding_fn = FakeEmbeddingFunction()
    instance._collection = instance._client.get_or_create_collection(
        name=f"test_{uuid.uuid4().hex}",
        embedding_function=instance._embedding_fn,
        metadata={"hnsw:space": "cosine"},
    )
    return instance


def test_save_and_count(mem):
    mem.save(query="agentes autónomos", response="Hallazgo sobre agentes en 2025.")

    assert mem._collection.count() == 1


def test_retrieve_similar_returns_results(mem):
    mem.save(query="modelos de razonamiento", response="Los LLMs mejoran en razonamiento lógico.")

    results = mem.retrieve_similar("razonamiento en IA")

    assert len(results) >= 1
    assert results[0]["query"] == "modelos de razonamiento"
    assert "content" in results[0]
    assert "similarity" in results[0]


def test_retrieve_similar_empty_memory(mem):
    results = mem.retrieve_similar("cualquier cosa")

    assert results == []


def test_save_multiple_and_retrieve(mem):
    mem.save(query="agentes", response="Sobre agentes de IA.")
    mem.save(query="LLMs", response="Sobre modelos de lenguaje.")
    mem.save(query="RAG systems", response="Sobre retrieval augmented generation.")

    assert mem._collection.count() == 3


def test_retrieve_respects_n_results(mem):
    for i in range(5):
        mem.save(query=f"tema {i}", response=f"Contenido {i} sobre IA.")

    results = mem.retrieve_similar("IA", n_results=2)

    assert len(results) <= 2
