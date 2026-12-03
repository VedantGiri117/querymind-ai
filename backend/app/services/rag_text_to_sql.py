from time import perf_counter

from app.models.sql_generation import SQLGeneration
from app.prompts.rag_text_to_sql import build_rag_system_prompt
from app.services.gemini import generate_text
from app.services.retrieval import retrieve_context
from app.services.schema import (
    extract_schema,
    format_schema_for_llm,
)


def generate_rag_sql(
    question: str,
    allow_fallback: bool = True,
    knowledge_k: int = 5,
    examples_k: int = 3,
) -> dict:

    question = question.strip()

    if not question:
        raise ValueError("Question cannot be empty.")

    if len(question) > 1000:
        raise ValueError("Question exceeds 1000 characters.")

    start_time = perf_counter()

    retrieved_context = retrieve_context(
        question=question,
        knowledge_k=knowledge_k,
        examples_k=examples_k,
    )

    schema_start = perf_counter()

    schema = extract_schema()

    schema_context = format_schema_for_llm(schema)

    schema_seconds = perf_counter() - schema_start

    system_prompt = build_rag_system_prompt(
        schema_context=schema_context,
        retrieved_context=retrieved_context,
    )

    response = generate_text(
        prompt=question,
        allow_fallback=allow_fallback,
        system_instruction=system_prompt,
        response_schema=SQLGeneration,
    )

    generation = SQLGeneration.model_validate_json(response["text"])

    retrieved_documents = [
        {
            "document_key": document["document_key"],
            "document_type": document["document_type"],
            "title": document["title"],
            "similarity": document["similarity"],
        }
        for document in (retrieved_context["knowledge"] + retrieved_context["examples"])
    ]

    return {
        "mode": "rag",
        "question": question,
        "status": generation.status,
        "sql": generation.sql,
        "explanation": generation.explanation,
        "model": response["model"],
        "fallback_used": response["fallback_used"],
        "latency_seconds": response["latency_seconds"],
        "input_tokens": response["input_tokens"],
        "output_tokens": response["output_tokens"],
        "total_tokens": response["total_tokens"],
        "prompt_characters": len(system_prompt),
        "schema_seconds": round(schema_seconds, 4),
        "retrieval": {
            "embedding_model": (retrieved_context["embedding_model"]),
            "embedding_requests": (retrieved_context["embedding_requests"]),
            "embedding_dimensions": (retrieved_context["embedding_dimensions"]),
            "knowledge_count": (retrieved_context["knowledge_count"]),
            "examples_count": (retrieved_context["examples_count"]),
            "embedding_seconds": (retrieved_context["embedding_seconds"]),
            "retrieval_seconds": (retrieved_context["retrieval_seconds"]),
            "total_seconds": (retrieved_context["total_seconds"]),
            "documents": retrieved_documents,
        },
        "generation_pipeline_seconds": round(
            perf_counter() - start_time,
            4,
        ),
    }
