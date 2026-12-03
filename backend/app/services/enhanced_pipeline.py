from time import perf_counter

from app.models.sql_generation import SQLGeneration
from app.services.enhanced_context import (
    prepare_enhanced_context,
)
from app.services.gemini import generate_text
from app.services.sql_correction import (
    execute_with_correction,
)


def combine_tokens(initial, correction):
    if initial is None or correction is None:
        return None

    return initial + correction


def run_enhanced_query(
    question: str,
    allow_fallback: bool = True,
    knowledge_k: int = 5,
    examples_k: int = 3,
) -> dict:

    start_time = perf_counter()

    context = prepare_enhanced_context(
        question=question,
        knowledge_k=knowledge_k,
        examples_k=examples_k,
    )

    response = generate_text(
        prompt=context["question"],
        system_instruction=context["system_prompt"],
        response_schema=SQLGeneration,
        allow_fallback=allow_fallback,
    )

    generation = SQLGeneration.model_validate_json(response["text"])

    result = execute_with_correction(
        question=context["question"],
        generation=generation,
        system_prompt=context["system_prompt"],
        allow_fallback=allow_fallback,
    )

    correction = result["correction"]

    schema = context["schema_linking"]

    retrieval = context["retrieved_context"]

    compatible = context["compatible_context"]

    selected_documents = [
        {
            "document_key": document["document_key"],
            "document_type": document["document_type"],
            "title": document["title"],
            "similarity": document["similarity"],
        }
        for document in (compatible["knowledge"] + compatible["examples"])
    ]

    return {
        **result,
        "mode": "enhanced",
        "question": context["question"],
        "model": response["model"],
        "fallback_used": (response["fallback_used"] or correction["fallback_used"]),
        "latency_seconds": round(
            response["latency_seconds"] + correction["latency_seconds"],
            4,
        ),
        "input_tokens": combine_tokens(
            response["input_tokens"],
            correction["input_tokens"],
        ),
        "output_tokens": combine_tokens(
            response["output_tokens"],
            correction["output_tokens"],
        ),
        "total_tokens": combine_tokens(
            response["total_tokens"],
            correction["total_tokens"],
        ),
        "initial_generation": {
            "model": response["model"],
            "fallback_used": response["fallback_used"],
            "input_tokens": response["input_tokens"],
            "output_tokens": response["output_tokens"],
            "total_tokens": response["total_tokens"],
            "latency_seconds": response["latency_seconds"],
        },
        "prompt_characters": context["prompt_characters"],
        "entity_linking": context["entity_linking"],
        "schema_linking": {
            "intent": schema["intent"],
            "original_table_count": (schema["original_table_count"]),
            "selected_table_count": (schema["selected_table_count"]),
            "original_column_count": (schema["original_column_count"]),
            "selected_column_count": (schema["selected_column_count"]),
            "table_reduction_pct": (schema["table_reduction_pct"]),
            "selected_tables": (schema["join_plan"]["selected_tables"]),
            "bridge_tables": (schema["join_plan"]["bridge_tables"]),
            "excluded_tables": (schema["join_plan"]["excluded_tables"]),
            "joins": schema["join_plan"]["joins"],
            "used_full_schema_fallback": (schema["used_full_schema_fallback"]),
            "fallback_reason": schema["fallback_reason"],
        },
        "retrieval": {
            "embedding_model": (retrieval["embedding_model"]),
            "embedding_dimensions": (retrieval["embedding_dimensions"]),
            "embedding_requests": (retrieval["embedding_requests"]),
            "knowledge_count": (compatible["knowledge_count"]),
            "examples_count": (compatible["examples_count"]),
            "original_document_count": (context["original_document_count"]),
            "selected_document_count": (context["selected_document_count"]),
            "excluded_document_count": (context["excluded_document_count"]),
            "embedding_seconds": (retrieval["embedding_seconds"]),
            "retrieval_seconds": (retrieval["retrieval_seconds"]),
            "total_seconds": retrieval["total_seconds"],
            "documents": selected_documents,
        },
        "context_seconds": context["context_seconds"],
        "total_seconds": round(
            perf_counter() - start_time,
            4,
        ),
    }
