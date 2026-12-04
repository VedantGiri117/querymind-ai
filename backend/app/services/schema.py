from sqlalchemy import inspect

from app.core.cache import ttl_cache
from app.db.readonly import readonly_engine

ALLOWED_SCHEMAS = {"retail"}


@ttl_cache(ttl_seconds=300, maxsize=8)
def extract_schema(schema_name: str = "retail") -> dict:
    if schema_name not in ALLOWED_SCHEMAS:
        raise ValueError("Schema is not allowed.")

    database_schema = {
        "schema": schema_name,
        "tables": [],
    }

    with readonly_engine.connect() as connection:
        inspector = inspect(connection)

        table_names = inspector.get_table_names(schema=schema_name)

        for table_name in sorted(table_names):
            columns = inspector.get_columns(
                table_name,
                schema=schema_name,
            )

            primary_key = inspector.get_pk_constraint(
                table_name,
                schema=schema_name,
            )

            foreign_keys = inspector.get_foreign_keys(
                table_name,
                schema=schema_name,
            )

            unique_constraints = inspector.get_unique_constraints(
                table_name,
                schema=schema_name,
            )

            check_constraints = inspector.get_check_constraints(
                table_name,
                schema=schema_name,
            )

            table = {
                "name": table_name,
                "columns": [
                    {
                        "name": column["name"],
                        "type": str(column["type"]),
                        "nullable": column["nullable"],
                    }
                    for column in columns
                ],
                "primary_key": primary_key.get("constrained_columns", []),
                "foreign_keys": [
                    {
                        "columns": fk["constrained_columns"],
                        "referenced_schema": (fk["referred_schema"] or schema_name),
                        "referenced_table": fk["referred_table"],
                        "referenced_columns": fk["referred_columns"],
                    }
                    for fk in foreign_keys
                ],
                "unique_constraints": [
                    constraint["column_names"] for constraint in unique_constraints
                ],
                "check_constraints": [
                    constraint["sqltext"] for constraint in check_constraints
                ],
            }

            database_schema["tables"].append(table)

    return database_schema


def format_schema_for_llm(database_schema: dict) -> str:
    lines = [
        "Database dialect: PostgreSQL",
        f"Schema: {database_schema['schema']}",
        "",
    ]

    for table in database_schema["tables"]:
        schema_name = database_schema["schema"]
        table_name = table["name"]

        lines.append(f"TABLE {schema_name}.{table_name}")

        for column in table["columns"]:
            nullable = "NULL" if column["nullable"] else "NOT NULL"

            lines.append(f"  - {column['name']}: {column['type']} {nullable}")

        if table["primary_key"]:
            primary_key = ", ".join(table["primary_key"])
            lines.append(f"  PRIMARY KEY: {primary_key}")

        for fk in table["foreign_keys"]:
            source = ", ".join(fk["columns"])
            target = ", ".join(fk["referenced_columns"])

            lines.append(
                f"  FOREIGN KEY: ({source}) -> "
                f"{fk['referenced_schema']}."
                f"{fk['referenced_table']}({target})"
            )

        for constraint in table["unique_constraints"]:
            columns = ", ".join(constraint)
            lines.append(f"  UNIQUE: ({columns})")

        for constraint in table["check_constraints"]:
            lines.append(f"  CHECK: {constraint}")

        lines.append("")

    return "\n".join(lines)
