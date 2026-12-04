from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import SQLAlchemyError

from app.services.schema import extract_schema

router = APIRouter(tags=["Schema Intelligence"])


@router.get("/schema")
def get_database_schema() -> dict:
    try:
        return extract_schema()
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=503,
            detail="Database schema is temporarily unavailable.",
        ) from exc
