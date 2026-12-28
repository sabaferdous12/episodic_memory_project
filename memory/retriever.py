import json
import numpy as np

from datetime import datetime, timezone
from pathlib import Path

from .embeddings import (
    EmbeddingService,
    EMBEDDING_MODEL,
    EMBEDDING_DIMENSION
)

from .store import MemoryStore
from .reranker import MultiFactorReranker


BASE_DIR = Path(__file__).resolve().parent.parent


class EpisodicMemoryRetriever:

    def __init__(self):

        self.embedding_service = EmbeddingService()

        self.reranker = MultiFactorReranker()

        self.store = MemoryStore(
            BASE_DIR / "episodic_memory.json"
        )

        index_dir = BASE_DIR / "vector_index"

        self.matrix = np.load(
            index_dir / "embeddings.npy",
            allow_pickle=False
        )

        with open(
            index_dir / "metadata.json",
            encoding="utf-8"
        ) as file:

            metadata = json.load(file)

        if metadata["model"] != EMBEDDING_MODEL:
            raise ValueError("Embedding model mismatch")

        if metadata["dimension"] != EMBEDDING_DIMENSION:
            raise ValueError("Embedding dimension mismatch")

        self.records = metadata["records"]

        if self.matrix.shape != (
            len(self.records),
            EMBEDDING_DIMENSION
        ):
            raise ValueError("Invalid index shape")

    def calculate_age(self, memory):

        now = datetime.now(timezone.utc)

        age = now - memory.created_at

        return max(
            0,
            age.total_seconds() / 86400
        )

    def retrieve(
        self,
        query,
        category="duplicate_payment",
        policy_version="1.0"
    ):

        active_memories = {
            memory.memory_id: memory
            for memory in self.store.get_active_memories()
            if memory.outcome == "verified_success"
        }

        eligible = []

        for index, record in enumerate(self.records):

            memory = active_memories.get(
                record["memory_id"]
            )

            if memory is None:
                continue

            if memory.category != category:
                continue

            if memory.policy_version != policy_version:
                continue

            eligible.append((index, memory))

        if not eligible:
            return [], []

        query_vector = (
            self.embedding_service.embed_query(query)
        )

        indices = [
            index for index, _ in eligible
        ]

        eligible_matrix = self.matrix[indices]

        similarities = eligible_matrix @ query_vector

        candidates = []

        for (_, memory), similarity in zip(
            eligible,
            similarities
        ):

            candidates.append({

                "memory_id": memory.memory_id,

                "similarity": float(
                    np.clip(similarity, -1, 1)
                ),

                "reliability": 0.90,

                "age_days": self.calculate_age(memory),

                "situation": memory.situation,

                "observations": memory.observations,

                "lesson": memory.lesson,

                "policy_version": memory.policy_version
            })

        candidates.sort(
            key=lambda item: item["similarity"],
            reverse=True
        )

        candidates = candidates[
            :self.reranker.config.candidate_k
        ]

        results = self.reranker.rerank(candidates)

        return candidates, results