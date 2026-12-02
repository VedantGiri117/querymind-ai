from time import perf_counter

from app.services.sql_executor import execute_sql
from app.services.text_to_sql import generate_sql


def run_query(
    question: str,
    allow_fallback: bool = True,
) -> dict:
    start_time = perf_counter()

    generation = generate_sql(
        question=question,
        allow_fallback=allow_fallback,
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
