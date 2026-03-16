import os
from datetime import datetime, timezone

import chromadb
from chromadb import EmbeddingFunction, Documents, Embeddings
from google import genai

from config import settings


class GoogleEmbeddingFunction(EmbeddingFunction):
    """Embedding function usando Google text-embedding-004 via google-genai."""

    def __init__(self) -> None:
        self._client = genai.Client(api_key=settings.google_api_key)

    def __call__(self, input: Documents) -> Embeddings:
        embeddings = []
        for text in input:
            result = self._client.models.embed_content(
                model="gemini-embedding-001",
                contents=text,
            )
            embeddings.append(result.embeddings[0].values)
        return embeddings


class ResearchMemory:
    """Memoria semántica para hallazgos de investigación."""

    COLLECTION_NAME = "research_findings"
    DB_PATH = "chroma_db"

    def __init__(self) -> None:
        self._client = chromadb.PersistentClient(path=self.DB_PATH)
        self._embedding_fn = GoogleEmbeddingFunction()
        self._collection = self._client.get_or_create_collection(
            name=self.COLLECTION_NAME,
            embedding_function=self._embedding_fn,
            metadata={"hnsw:space": "cosine"},
        )

    def save(self, query: str, response: str) -> None:
        """Guarda un hallazgo de investigación."""
        doc_id = f"research_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%f')}"
        self._collection.add(
            ids=[doc_id],
            documents=[response],
            metadatas=[{
                "query": query,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }],
        )

    def retrieve_similar(self, query: str, n_results: int = 3) -> list[dict]:
        """Recupera hallazgos previos semánticamente similares."""
        count = self._collection.count()
        if count == 0:
            return []

        results = self._collection.query(
            query_texts=[query],
            n_results=min(n_results, count),
            include=["documents", "metadatas", "distances"],
        )

        findings = []
        for doc, meta, distance in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0],
        ):
            similarity = 1 - distance
            if similarity >= 0.5:  # umbral mínimo de relevancia
                findings.append({
                    "content": doc,
                    "query": meta.get("query", ""),
                    "timestamp": meta.get("timestamp", ""),
                    "similarity": round(similarity, 3),
                })

        return findings
