import cortex
import numpy as np


EMBEDDING_MODEL = "gemini-embedding-2"

EMBEDDING_DIMENSION = 768


class EmbeddingService:

    def __init__(self):

        # Auth is handled by the local cx proxy (cortex-devkit); no API key needed.
        self.client = cortex.openai()

    def generate_embedding(self, text):

        # One text per request: gemini-embedding-2 on Cortex merges a list
        # input into a single embedding.
        response = self.client.embeddings.create(
            model=EMBEDDING_MODEL,
            input=text,
            dimensions=EMBEDDING_DIMENSION
        )

        vector = np.asarray(
            response.data[0].embedding,
            dtype=np.float32
        )

        if vector.shape != (EMBEDDING_DIMENSION,):
            raise ValueError("Unexpected embedding dimensions")

        norm = np.linalg.norm(vector)

        if not np.isfinite(norm) or norm == 0:
            raise ValueError("Invalid embedding")

        return vector / norm

    def embed_document(self, text):

        formatted_text = (
            "title: Historical complaint investigation"
            f" | text: {text}"
        )

        return self.generate_embedding(formatted_text)

    def embed_query(self, text):

        formatted_text = (
            f"task: search result | query: {text}"
        )

        return self.generate_embedding(formatted_text)