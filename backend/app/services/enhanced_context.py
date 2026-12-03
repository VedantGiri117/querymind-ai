from time import perf_counter

from app.prompts.enhanced_text_to_sql import (
    build_enhanced_system_prompt,
    filter_retrieved_context,
)
from app.services.entity_linker import link_entities
from app.services.retrieval import retrieve_context
from app.services.schema import extract_schema
from app.services.schema_linker import select_schema


def prepare_enhanced_context(
    question: str,
    knowledge_k: int = 5,
    examples_k: int = 3,
) -> dict:

    question = question.strip()

    if not question:
        raise ValueError("Question cannot be empty.")

    if len(question) > 1000:
        raise ValueError("Question exceeds 1000 characters.")

    start_time = perf_counter()

    schema = extract_schema()

    entity_result = link_entities(question)

    retrieved_context = retrieve_context(
        question=question,
        knowledge_k=knowledge_k,
        examples_k=examples_k,
    )

    schema_result = select_schema(
        question=question,
        schema=schema,
        entity_result=entity_result,
        retrieved_context=retrieved_context,
    )

    compatible = filter_retrieved_context(
        retrieved_context,
        schema_result["join_plan"]["selected_tables"],
    )

    system_prompt = build_enhanced_system_prompt(
        schema_result,
        retrieved_context,
    )

    original_document_count = len(retrieved_context["knowledge"]) + len(
        retrieved_context["examples"]
    )

    selected_document_count = (
        compatible["knowledge_count"] + compatible["examples_count"]
    )

    return {
        "question": question,
        "system_prompt": system_prompt,
        "prompt_characters": len(system_prompt),
        "full_schema": schema,
        "entity_linking": entity_result,
        "schema_linking": schema_result,
        "retrieved_context": retrieved_context,
        "compatible_context": compatible,
        "original_document_count": (original_document_count),
        "selected_document_count": (selected_document_count),
        "excluded_document_count": (original_document_count - selected_document_count),
        "context_seconds": round(
            perf_counter() - start_time,
            4,
        ),
    }
