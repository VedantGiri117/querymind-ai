
from fastapi import FastAPI

app = FastAPI(
    title="QueryMind AI",
    description="India-first, research-inspired AI data intelligence platform",
    version="0.1.0"
)


@app.get("/")
def root():
    return {
        "message": "Welcome to QueryMind AI"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "QueryMind AI",
        "version": "0.1.0"
    }
