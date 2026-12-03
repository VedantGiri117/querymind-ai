from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

DocumentType = Literal[
    "table_description",
    "business_rule",
    "domain_vocabulary",
    "relationship",
    "sql_example",
]


class KnowledgeMetadata(BaseModel):
    model_config = ConfigDict(extra="allow")

    tables: list[str] = Field(min_length=1)


class KnowledgeDocument(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    document_key: str = Field(
        min_length=1,
        max_length=150,
        pattern=r"^[a-z0-9_.-]+$",
    )

    document_type: DocumentType

    title: str = Field(
        min_length=1,
        max_length=250,
    )

    content: str = Field(min_length=1)

    metadata: KnowledgeMetadata
