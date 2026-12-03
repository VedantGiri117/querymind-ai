import json
from time import perf_counter

from sqlalchemy import text

from app.core.config import settings
from app.db.knowledge import knowledge_engine
from app.services.embeddings import generate_embedding

MAX_TOP_K = 10

DEFAULT_KNOWLEDGE_K = 5
DEFAULT_EXAMPLES_K = 3


SEARCH_SQL = text("""
    SELECT
        document_key,
        document_type,
        title,
        content,
        metadata,
        embedding OPERATOR(public.<=>)
            CAST(:embedding AS public.vector)
            AS distance

    FROM knowledge.documents

    WHERE embedding_model = :embedding_model

    AND (
        (
            :examples_only = TRUE
            AND document_type = 'sql_example'
            AND metadata -> 'verified' = 'true'::jsonb
        )
        OR
        (
            :examples_only = FALSE
            AND document_type <> 'sql_example'
        )
    )

    ORDER BY distance ASC, document_key ASC

    LIMIT :top_k
""")


def search_documents(
    connection,
    query_vector: list[float],
    top_k: int,
    examples_only: bool,
) -> list[dict]:

    parameters = {
        "embedding": json.dumps(
            query_vector,
            allow_nan=False,
        ),
        "embedding_model": settings.gemini_embedding_model,
        "top_k": top_k,
        "examples_only": examples_only,
    }

    result = connection.execute(
        SEARCH_SQL,
        parameters,
    )

    documents = []

    for row in result.mappings():
        document = dict(row)

        distance = float(document.pop("distance"))

        document["cosine_distance"] = round(distance, 6)

        document["similarity"] = round(1 - distance, 6)

        documents.append(document)

    return documents


def retrieve_context(
    question: str,
    knowledge_k: int = DEFAULT_KNOWLEDGE_K,
    examples_k: int = DEFAULT_EXAMPLES_K,
) -> dict:

    question = question.strip()

    if not question:
        raise ValueError("Retrieval question cannot be empty.")

    if len(question) > 1000:
        raise ValueError("Question exceeds 1000 characters.")

    for value in (knowledge_k, examples_k):
        if not 1 <= value <= MAX_TOP_K:
            raise ValueError(f"Top-K must be between 1 and {MAX_TOP_K}.")

    total_start = perf_counter()

    embedding_start = perf_counter()

    query_vector = generate_embedding(
        question,
        task_type="RETRIEVAL_QUERY",
    )

    embedding_seconds = perf_counter() - embedding_start

    retrieval_start = perf_counter()

    with knowledge_engine.connect() as conn:
        conn.exec_driver_sql("SET TRANSACTION READ ONLY")

        conn.exec_driver_sql("SET LOCAL statement_timeout = '5s'")

        knowledge = search_documents(
            connection=conn,
            query_vector=query_vector,
            top_k=knowledge_k,
            examples_only=False,
        )

        examples = search_documents(
            connection=conn,
            query_vector=query_vector,
            top_k=examples_k,
            examples_only=True,
        )

    retrieval_seconds = perf_counter() - retrieval_start

    return {
        "question": question,
        "embedding_model": (settings.gemini_embedding_model),
        "embedding_dimensions": len(query_vector),
        "embedding_requests": 1,
        "knowledge": knowledge,
        "examples": examples,
        "knowledge_count": len(knowledge),
        "examples_count": len(examples),
        "embedding_seconds": round(embedding_seconds, 4),
        "retrieval_seconds": round(retrieval_seconds, 4),
        "total_seconds": round(perf_counter() - total_start, 4),
    }
