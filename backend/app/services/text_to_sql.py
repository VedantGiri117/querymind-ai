from app.models.sql_generation import SQLGeneration
from app.prompts.text_to_sql import build_system_prompt
from app.services.gemini import generate_text
from app.services.schema import (
    extract_schema,
    format_schema_for_llm,
)


def generate_sql(
    question: str,
    allow_fallback: bool = True,
) -> dict:
    question = question.strip()

    if not question:
        raise ValueError("Question cannot be empty.")

    if len(question) > 1000:
        raise ValueError("Question cannot exceed 1000 characters.")

    database_schema = extract_schema()

    schema_context = format_schema_for_llm(database_schema)

    system_prompt = build_system_prompt(schema_context)

    response = generate_text(
        prompt=question,
        system_instruction=system_prompt,
        response_schema=SQLGeneration,
        allow_fallback=allow_fallback,
    )

    parsed = SQLGeneration.model_validate_json(response["text"])

    return {
        "question": question,
        "status": parsed.status,
        "sql": parsed.sql,
        "explanation": parsed.explanation,
        "model": response["model"],
        "fallback_used": response["fallback_used"],
        "latency_seconds": response["latency_seconds"],
        "input_tokens": response["input_tokens"],
        "output_tokens": response["output_tokens"],
        "total_tokens": response["total_tokens"],
    }
