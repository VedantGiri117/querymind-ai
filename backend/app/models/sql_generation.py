from typing import Literal

from pydantic import BaseModel, model_validator


class SQLGeneration(BaseModel):
    status: Literal[
        "success",
        "clarification_required",
        "unsupported",
    ]

    sql: str
    explanation: str

    @model_validator(mode="after")
    def validate_result(self):
        if self.status == "success" and not self.sql.strip():
            raise ValueError("Successful generation requires SQL.")

        if self.status != "success" and self.sql.strip():
            raise ValueError("Unsuccessful generation must not contain SQL.")

        return self
