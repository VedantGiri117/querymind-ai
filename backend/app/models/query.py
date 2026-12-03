from typing import Annotated, Literal

from pydantic import BaseModel, StringConstraints


class QueryRequest(BaseModel):
    question: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1,
            max_length=1000,
        ),
    ]

    allow_fallback: bool = True

    mode: Literal[
        "baseline",
        "rag",
        "enhanced",
    ] = "baseline"
