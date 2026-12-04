from math import isfinite, sqrt
from typing import Literal

from google.genai import types

from app.core.config import settings
from app.core.provider import provider_client

EmbeddingTask = Literal[
    "RETRIEVAL_DOCUMENT",
    "RETRIEVAL_QUERY",
    "SEMANTIC_SIMILARITY",
]


def normalize_vector(vector: list[float]) -> list[float]:
    if not vector or not all(isfinite(v) for v in vector):
        raise ValueError("Invalid embedding vector.")

    magnitude = sqrt(sum(value * value for value in vector))

    if magnitude == 0:
        raise ValueError("Cannot normalize a zero vector.")

    return [value / magnitude for value in vector]


def generate_embedding(
    content: str,
    task_type: EmbeddingTask = "RETRIEVAL_DOCUMENT",
) -> list[float]:

    content = content.strip()

    if not content:
        raise ValueError("Embedding content cannot be empty.")

    with provider_client(
        operation="embedding",
        model=settings.gemini_embedding_model,
    ) as client:
        response = client.models.embed_content(
            model=settings.gemini_embedding_model,
            contents=content,
            config=types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=(settings.embedding_dimensions),
            ),
        )

    if not response.embeddings:
        raise RuntimeError("Embedding model returned no vectors.")

    values = response.embeddings[0].values

    if values is None:
        raise RuntimeError("Embedding values are missing.")

    vector = [float(value) for value in values]

    if len(vector) != settings.embedding_dimensions:
        raise RuntimeError("Unexpected embedding dimensions.")

    return normalize_vector(vector)


def cosine_similarity(
    vector_a: list[float],
    vector_b: list[float],
) -> float:

    if len(vector_a) != len(vector_b):
        raise ValueError("Vectors must have the same dimensions.")

    a = normalize_vector(vector_a)
    b = normalize_vector(vector_b)

    similarity = sum(x * y for x, y in zip(a, b))

    return max(-1.0, min(1.0, similarity))
