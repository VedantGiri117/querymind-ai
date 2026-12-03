from time import perf_counter

from app.services.rag_text_to_sql import generate_rag_sql
from app.services.sql_executor import execute_sql


def run_rag_query(
    question: str,
    allow_fallback: bool = True,
    knowledge_k: int = 5,
    examples_k: int = 3,
) -> dict:

    start_time = perf_counter()

    generation = generate_rag_sql(
        question=question,
        allow_fallback=allow_fallback,
        knowledge_k=knowledge_k,
        examples_k=examples_k,
    )

    if generation["status"] != "success":
        return {
            **generation,
            "execution": None,
            "total_seconds": round(
                perf_counter() - start_time,
                4,
            ),
        }

    execution = execute_sql(generation["sql"])

    return {
        **generation,
        "execution": execution,
        "total_seconds": round(
            perf_counter() - start_time,
            4,
        ),
    }
