import hashlib
import json
from time import perf_counter

from sqlalchemy import text

from app.core.config import settings
from app.db.connection import engine
from app.ingestion.knowledge_loader import (
    BASE_DIR,
    load_knowledge,
)
from app.models.knowledge import KnowledgeDocument
from app.services.embeddings import generate_embedding

VERIFIED_EXAMPLES_FILE = BASE_DIR / "data/knowledge/verified_sql_examples.json"

EMBEDDING_TASK = "RETRIEVAL_DOCUMENT"
EMBEDDING_FORMAT_VERSION = 1


def load_all_documents() -> list[KnowledgeDocument]:
    knowledge = load_knowledge()

    examples = load_knowledge(VERIFIED_EXAMPLES_FILE)

    for example in examples:
        metadata = example.metadata.model_dump()

        if (
            example.document_type != "sql_example"
            or metadata.get("verified") is not True
        ):
            raise ValueError("Unverified SQL example detected.")

    documents = knowledge + examples

    keys = [document.document_key for document in documents]

    if len(keys) != len(set(keys)):
        raise ValueError("Duplicate document keys detected.")

    return documents


def build_embedding_text(
    document: KnowledgeDocument,
) -> str:
    return f"Title: {document.title}\nContent: {document.content}"


def calculate_content_hash(
    document: KnowledgeDocument,
) -> str:
    payload = {
        "document": document.model_dump(mode="json"),
        "embedding_model": settings.gemini_embedding_model,
        "embedding_dimensions": settings.embedding_dimensions,
        "embedding_task": EMBEDDING_TASK,
        "format_version": EMBEDDING_FORMAT_VERSION,
    }

    canonical_json = json.dumps(
        payload,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
    )

    return hashlib.sha256(canonical_json.encode("utf-8")).hexdigest()


def get_existing_documents() -> dict:
    with engine.connect() as conn:
        result = conn.execute(
            text("""
                SELECT
                    document_key,
                    content_hash,
                    embedding_model
                FROM knowledge.documents
            """)
        )

        return {
            row["document_key"]: {
                "content_hash": row["content_hash"],
                "embedding_model": row["embedding_model"],
            }
            for row in result.mappings()
        }


def upsert_document(
    document: KnowledgeDocument,
    embedding: list[float],
    content_hash: str,
) -> None:
    metadata = document.metadata.model_dump(mode="json")

    parameters = {
        "document_key": document.document_key,
        "document_type": document.document_type,
        "title": document.title,
        "content": document.content,
        "metadata": json.dumps(
            metadata,
            ensure_ascii=False,
        ),
        "embedding": json.dumps(
            embedding,
            allow_nan=False,
        ),
        "embedding_model": settings.gemini_embedding_model,
        "content_hash": content_hash,
    }

    with engine.begin() as conn:
        conn.execute(
            text("""
                INSERT INTO knowledge.documents (
                    document_key,
                    document_type,
                    title,
                    content,
                    metadata,
                    embedding,
                    embedding_model,
                    content_hash
                )
                VALUES (
                    :document_key,
                    :document_type,
                    :title,
                    :content,
                    CAST(:metadata AS JSONB),
                    CAST(:embedding AS public.vector),
                    :embedding_model,
                    :content_hash
                )
                ON CONFLICT (document_key)
                DO UPDATE SET
                    document_type = EXCLUDED.document_type,
                    title = EXCLUDED.title,
                    content = EXCLUDED.content,
                    metadata = EXCLUDED.metadata,
                    embedding = EXCLUDED.embedding,
                    embedding_model = EXCLUDED.embedding_model,
                    content_hash = EXCLUDED.content_hash,
                    updated_at = NOW()
            """),
            parameters,
        )


def ingest_knowledge() -> dict:
    if settings.embedding_dimensions != 768:
        raise ValueError("Database requires 768-dimensional embeddings.")

    start_time = perf_counter()

    documents = load_all_documents()

    existing_documents = get_existing_documents()

    source_keys = {document.document_key for document in documents}

    stale_keys = set(existing_documents) - source_keys

    if stale_keys:
        raise RuntimeError(
            f"Stored documents absent from source: "
            f"{sorted(stale_keys)}. Review before ingestion."
        )

    statistics = {
        "total_documents": len(documents),
        "inserted": 0,
        "updated": 0,
        "skipped": 0,
        "embedding_requests": 0,
    }

    for index, document in enumerate(documents, start=1):
        key = document.document_key

        content_hash = calculate_content_hash(document)

        existing = existing_documents.get(key)

        if (
            existing
            and existing["content_hash"] == content_hash
            and existing["embedding_model"] == settings.gemini_embedding_model
        ):
            statistics["skipped"] += 1

            print(f"[{index}/{len(documents)}] SKIPPED: {key}")
            continue

        embedding_text = build_embedding_text(document)

        statistics["embedding_requests"] += 1

        embedding = generate_embedding(
            embedding_text,
            task_type=EMBEDDING_TASK,
        )

        upsert_document(
            document,
            embedding,
            content_hash,
        )

        if existing:
            statistics["updated"] += 1
            action = "UPDATED"
        else:
            statistics["inserted"] += 1
            action = "INSERTED"

        print(f"[{index}/{len(documents)}] {action}: {key}")

    statistics["elapsed_seconds"] = round(
        perf_counter() - start_time,
        3,
    )

    return statistics


if __name__ == "__main__":
    result = ingest_knowledge()

    print("\nKnowledge ingestion summary:")
    print(json.dumps(result, indent=4))
