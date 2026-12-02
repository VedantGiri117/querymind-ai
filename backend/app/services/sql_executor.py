from datetime import date, datetime
from decimal import Decimal
from time import perf_counter

from sqlalchemy.exc import SQLAlchemyError

from app.db.readonly import readonly_engine
from app.security.sql_validator import (
    MAX_RESULT_ROWS,
    validate_sql,
)


class SQLExecutionError(RuntimeError):
    """Raised when validated SQL cannot be executed."""


def serialize_value(value):
    if isinstance(value, Decimal):
        return str(value)

    if isinstance(value, (date, datetime)):
        return value.isoformat()

    return value


def execute_sql(sql: str) -> dict:
    validated_sql = validate_sql(sql)

    start_time = perf_counter()

    try:
        with readonly_engine.connect() as connection:
            connection.exec_driver_sql("SET TRANSACTION READ ONLY")

            connection.exec_driver_sql("SET LOCAL statement_timeout = '5s'")

            connection.exec_driver_sql("SET LOCAL lock_timeout = '2s'")

            connection.exec_driver_sql("SET LOCAL search_path = pg_catalog, retail")

            result = connection.exec_driver_sql(
                validated_sql,
                execution_options={"no_parameters": True},
            )

            columns = list(result.keys())

            if len(columns) != len(set(columns)):
                raise SQLExecutionError("Duplicate result column names.")

            records = result.fetchmany(MAX_RESULT_ROWS + 1)

            if len(records) > MAX_RESULT_ROWS:
                raise SQLExecutionError("Result exceeds permitted row limit.")

            rows = [
                {column: serialize_value(value) for column, value in zip(columns, row)}
                for row in records
            ]

    except SQLAlchemyError as exc:
        raise SQLExecutionError("Database query execution failed.") from exc

    elapsed_time = perf_counter() - start_time

    return {
        "validated_sql": validated_sql,
        "columns": columns,
        "rows": rows,
        "row_count": len(rows),
        "row_limit": MAX_RESULT_ROWS,
        "execution_seconds": round(elapsed_time, 4),
    }
