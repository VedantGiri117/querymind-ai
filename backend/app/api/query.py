import logging

from fastapi import APIRouter, Depends, HTTPException
from google.genai.errors import APIError
from httpx import TimeoutException, TransportError
from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from app.models.query import QueryRequest
from app.security.request_guard import protect_query
from app.security.sql_validator import SQLValidationError
from app.services.enhanced_pipeline import run_enhanced_query
from app.services.query_pipeline import run_query
from app.services.rag_pipeline import run_rag_query
from app.services.sql_executor import SQLExecutionError

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Query Intelligence"])


def build_answer(result: dict) -> str:
    if result["status"] != "success":
        return result["explanation"]

    execution = result["execution"]

    rows = execution["rows"]
    columns = execution["columns"]

    if not rows:
        return "No matching records were found."

    if len(rows) == 1 and len(columns) == 1:
        column = columns[0]
        value = rows[0][column]

        if value is None:
            return "No numerical or data value was returned."

        label = column.replace("_", " ").capitalize()

        return f"{label}: {value}"

    return (
        f"The query returned {execution['row_count']} rows. "
        "See the result table for details."
    )


@router.post(
    "/query",
    dependencies=[Depends(protect_query)],
)
def query_database(request: QueryRequest) -> dict:
    try:
        if request.mode == "enhanced":
            result = run_enhanced_query(
                question=request.question,
                allow_fallback=request.allow_fallback,
            )

        elif request.mode == "rag":
            result = run_rag_query(
                question=request.question,
                allow_fallback=request.allow_fallback,
            )

        else:
            result = run_query(
                question=request.question,
                allow_fallback=request.allow_fallback,
            )

        result["mode"] = request.mode

        result.setdefault("retrieval", None)
        result.setdefault("entity_linking", None)
        result.setdefault("schema_linking", None)
        result.setdefault("correction", None)

        result["answer"] = build_answer(result)

        return result

    except SQLValidationError as exc:
        raise HTTPException(
            status_code=422,
            detail="Generated SQL violates query policy.",
        ) from exc

    except SQLExecutionError as exc:
        raise HTTPException(
            status_code=500,
            detail="Unable to execute the generated query.",
        ) from exc

    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=503,
            detail="Database temporarily unavailable.",
        ) from exc

    except TimeoutException as exc:
        logger.warning(
            "AI service timeout: mode=%s",
            request.mode,
        )

        raise HTTPException(
            status_code=504,
            detail="AI service timed out. Please try again.",
        ) from exc

    except TransportError as exc:
        logger.warning(
            "AI transport failure: mode=%s error=%s",
            request.mode,
            type(exc).__name__,
        )

        raise HTTPException(
            status_code=503,
            detail="Unable to connect to the AI service.",
        ) from exc

    except APIError as exc:
        logger.warning(
            "Gemini API failure: code=%s, mode=%s",
            exc.code,
            request.mode,
        )

        status_code = 503 if exc.code in (429, 500, 502, 503, 504) else 502

        raise HTTPException(
            status_code=status_code,
            detail="AI service request failed.",
        ) from exc

    except ValidationError as exc:
        raise HTTPException(
            status_code=502,
            detail="AI returned an invalid response.",
        ) from exc

    except RuntimeError as exc:
        raise HTTPException(
            status_code=502,
            detail="Unable to process the AI response.",
        ) from exc
