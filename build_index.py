import json
import numpy as np

from pathlib import Path

from memory.store import MemoryStore

from memory.embeddings import (
    EmbeddingService,
    EMBEDDING_MODEL,
    EMBEDDING_DIMENSION
)


BASE_DIR = Path(__file__).resolve().parent

INDEX_DIR = BASE_DIR / "vector_index"

INDEX_DIR.mkdir(exist_ok=True)


def build_embedding_text(memory):

    observations = sorted(
        set(memory.observations)
    )

    evidence = ". ".join(observations)

    return (
        f"Category: {memory.category}. "
        f"Situation: {memory.situation}. "
        f"Evidence: {evidence}."
    )


def build_index():

    store = MemoryStore(
        BASE_DIR / "episodic_memory.json"
    )

    memories = [
        memory
        for memory in store.get_active_memories()
        if memory.outcome == "verified_success"
    ]

    if not memories:
        raise ValueError("No eligible active memories")

    embedding_service = EmbeddingService()

    vectors = []

    metadata = []

    for memory in memories:

        print("\nProcessing:", memory.memory_id)

        text = build_embedding_text(memory)

        print("Embedding text:", text)

        vector = embedding_service.embed_document(text)

        vectors.append(vector)

        metadata.append({
            "memory_id": memory.memory_id,
            "embedding_text": text
        })

        print("Embedding shape:", vector.shape)

    matrix = np.stack(vectors)

    np.save(
        INDEX_DIR / "embeddings.npy",
        matrix
    )

    index_metadata = {
        "model": EMBEDDING_MODEL,
        "dimension": EMBEDDING_DIMENSION,
        "records": metadata
    }

    with open(
        INDEX_DIR / "metadata.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            index_metadata,
            file,
            indent=4
        )

    print("\nIndex successfully created")

    print("Total memories:", len(memories))

    print("Embedding matrix shape:", matrix.shape)


if __name__ == "__main__":

    build_index()