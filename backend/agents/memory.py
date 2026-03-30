from __future__ import annotations

import json
import logging
from typing import Iterable

import numpy as np
from sqlmodel import Session, select

from backend.models import MemoryEmbedding

logger = logging.getLogger(__name__)


class AdaptiveMemory:
    """Stores and retrieves user memories with lightweight vector similarity."""

    def __init__(self, embedding_provider):
        self.embedding_provider = embedding_provider

    def _cosine_similarity(self, a: np.ndarray, b: np.ndarray) -> float:
        denominator = np.linalg.norm(a) * np.linalg.norm(b)
        if denominator == 0:
            return 0.0
        return float(np.dot(a, b) / denominator)

    def store_memory(
        self,
        db: Session,
        user_id: int,
        text: str,
        source_message_id: int | None = None,
        importance: float = 0.5,
    ) -> MemoryEmbedding:
        vector = self.embedding_provider.embed(text)
        row = MemoryEmbedding(
            user_id=user_id,
            source_message_id=source_message_id,
            text=text,
            embedding=json.dumps(vector),
            importance=max(0.0, min(1.0, importance)),
        )
        db.add(row)
        db.commit()
        db.refresh(row)
        return row

    def retrieve_context(
        self,
        db: Session,
        user_id: int,
        query: str,
        k: int = 5,
    ) -> list[str]:
        query_vec = np.array(self.embedding_provider.embed(query), dtype=np.float32)
        candidates = db.exec(
            select(MemoryEmbedding).where(MemoryEmbedding.user_id == user_id)
        ).all()

        scored: list[tuple[float, str]] = []
        for memory in candidates:
            try:
                vec = np.array(json.loads(memory.embedding), dtype=np.float32)
                similarity = self._cosine_similarity(query_vec, vec)
                score = (0.85 * similarity) + (0.15 * memory.importance)
                scored.append((score, memory.text))
            except (ValueError, json.JSONDecodeError) as exc:
                logger.warning("Skipping malformed memory embedding id=%s: %s", memory.id, exc)

        scored.sort(key=lambda item: item[0], reverse=True)
        return [item[1] for item in scored[:k]]


class DeterministicEmbeddingProvider:
    """Dependency-free embedding fallback for local dev/testing."""

    def embed(self, text: str) -> list[float]:
        if not text:
            return [0.0] * 64
        buckets = np.zeros(64, dtype=np.float32)
        for token in text.lower().split():
            buckets[hash(token) % 64] += 1.0
        norm = np.linalg.norm(buckets)
        if norm > 0:
            buckets /= norm
        return buckets.tolist()


class OpenAIEmbeddingProvider:
    def __init__(self, client, model: str = "text-embedding-3-small"):
        self.client = client
        self.model = model

    def embed(self, text: str) -> list[float]:
        response = self.client.embeddings.create(model=self.model, input=text)
        return list(response.data[0].embedding)
