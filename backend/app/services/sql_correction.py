from time import perf_counter

from sqlalchemy.exc import DBAPIError

from app.models.sql_generation import SQLGeneration
from app.prompts.sql_correction import (
    build_correction_prompt,
)
from app.services.gemini import generate_text
from app.services.sql_executor import (
    SQLExecutionError,
    execute_sql,
)

MAX_CORRECTION_ATTEMPTS = 1


CORRECTABLE_ERRORS = {
    "42703": "The query references an undefined column.",
    "42P01": "The query references an undefined table.",
    "42803": "The query contains an invalid grouping.",
    "42883": "A function or operator is undefined.",
    "42804": "The query contains a datatype mismatch.",
    "42601": "The query contains a SQL syntax error.",
    "42P10": "The query contains an invalid column reference.",
    "42702": "The query contains an ambiguous column.",
}


def extract_sqlstate(
    error: SQLExecutionError,
) -> str | None:

    cause = error.__cause__

    if not isinstance(cause, DBAPIError):
        return None

    if cause.connection_invalidated:
        return None

    return getattr(
        cause.orig,
        "sqlstate",
        None,
    )


def get_correction_reason(
    error: SQLExecutionError,
) -> dict | None:

    sqlstate = extract_sqlstate(error)

    if sqlstate not in CORRECTABLE_ERRORS:
        return None

    return {
        "sqlstate": sqlstate,
        "description": CORRECTABLE_ERRORS[sqlstate],
    }


def execute_with_correction(
    question: str,
    generation: SQLGeneration,
    system_prompt: str,
    allow_fallback: bool = True,
) -> dict:

    start_time = perf_counter()

    correction = {
        "attempted": False,
        "attempts": 0,
        "successful": False,
        "sqlstate": None,
        "reason": None,
        "model": None,
        "fallback_used": False,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "latency_seconds": 0.0,
    }

    def build_result(
        final_generation,
        execution,
    ):
        return {
            **final_generation.model_dump(),
            "initial_sql": generation.sql,
            "execution": execution,
            "correction": correction,
            "execution_pipeline_seconds": round(
                perf_counter() - start_time,
                4,
            ),
        }

    if generation.status != "success":
        return build_result(
            generation,
            None,
        )

    try:
        execution = execute_sql(generation.sql)

        return build_result(
            generation,
            execution,
        )

    except SQLExecutionError as exc:
        reason = get_correction_reason(exc)

        if reason is None:
            raise

        correction["attempted"] = True
        correction["attempts"] = MAX_CORRECTION_ATTEMPTS
        correction["sqlstate"] = reason["sqlstate"]
        correction["reason"] = reason["description"]

    correction_system, correction_user = build_correction_prompt(
        system_prompt=system_prompt,
        question=question,
        failed_sql=generation.sql,
        sqlstate=reason["sqlstate"],
        error_description=reason["description"],
    )

    response = generate_text(
        prompt=correction_user,
        system_instruction=correction_system,
        response_schema=SQLGeneration,
        allow_fallback=allow_fallback,
    )

    corrected_generation = SQLGeneration.model_validate_json(response["text"])

    correction.update(
        {
            "model": response["model"],
            "fallback_used": response["fallback_used"],
            "input_tokens": response["input_tokens"],
            "output_tokens": response["output_tokens"],
            "total_tokens": response["total_tokens"],
            "latency_seconds": response["latency_seconds"],
        }
    )

    if corrected_generation.status != "success":
        return build_result(
            corrected_generation,
            None,
        )

    execution = execute_sql(corrected_generation.sql)

    correction["successful"] = True

    return build_result(
        corrected_generation,
        execution,
    )
