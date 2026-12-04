from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import SQLAlchemyError

from app.api.query import router as query_router
from app.api.schema import router as schema_router
from app.db.connection import check_database_connection

app = FastAPI(
    title="QueryMind AI",
    description="India-first, research-inspired AI data intelligence platform",
    version="0.1.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

app.include_router(query_router)
app.include_router(schema_router)


@app.get("/")
def root():
    return {"message": "Welcome to QueryMind AI"}


@app.get("/health")
def health_check():

    try:
        database_status = check_database_connection()
    except SQLAlchemyError:
        database_status = False

    if not database_status:
        raise HTTPException(status_code=503, detail="Database unavailable")

    return {
        "status": "healthy",
        "service": "QueryMind AI",
        "version": "0.1.0",
        "database": "connected",
    }
