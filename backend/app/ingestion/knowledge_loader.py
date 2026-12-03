from collections import Counter
from pathlib import Path

from pydantic import TypeAdapter

from app.models.knowledge import KnowledgeDocument
from app.security.sql_validator import ALLOWED_TABLES

BASE_DIR = Path(__file__).resolve().parents[3]

KNOWLEDGE_FILE = BASE_DIR / "data" / "knowledge" / "retail_knowledge.json"

ALLOWED_KNOWLEDGE_TABLES = {f"retail.{table}" for table in ALLOWED_TABLES}


def load_knowledge(
    file_path: Path = KNOWLEDGE_FILE,
) -> list[KnowledgeDocument]:

    if not file_path.is_file():
        raise FileNotFoundError(f"Knowledge file not found: {file_path.name}")

    adapter = TypeAdapter(list[KnowledgeDocument])

    documents = adapter.validate_json(file_path.read_text(encoding="utf-8"))

    if not documents:
        raise ValueError("Knowledge file is empty.")

    seen_keys = set()

    for document in documents:
        key = document.document_key

        if key in seen_keys:
            raise ValueError(f"Duplicate document key: {key}")

        seen_keys.add(key)

        unknown_tables = set(document.metadata.tables) - ALLOWED_KNOWLEDGE_TABLES

        if unknown_tables:
            raise ValueError(f"Unknown tables in {key}: {sorted(unknown_tables)}")

    return documents


def summarize_knowledge(
    documents: list[KnowledgeDocument],
) -> dict:

    type_counts = Counter(document.document_type for document in documents)

    referenced_tables = {
        table for document in documents for table in document.metadata.tables
    }

    return {
        "total_documents": len(documents),
        "document_types": dict(sorted(type_counts.items())),
        "referenced_tables": sorted(referenced_tables),
    }
