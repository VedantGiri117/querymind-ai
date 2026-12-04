import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError

MAX_SQL_LENGTH = 10000
MAX_RESULT_ROWS = 200
MAX_JOINS = 8

ALLOWED_TABLES = {
    "categories",
    "cities",
    "customers",
    "order_items",
    "orders",
    "payment_methods",
    "payments",
    "products",
    "states",
}

ALLOWED_NODES = {
    # Query structure
    "Select",
    "From",
    "Table",
    "TableAlias",
    "Join",
    "Column",
    "Identifier",
    "Alias",
    "Star",
    "Distinct",
    # Clauses
    "Where",
    "Group",
    "Having",
    "Order",
    "Ordered",
    "Limit",
    # Values
    "Literal",
    "Null",
    "Boolean",
    "Paren",
    "Tuple",
    # Comparisons and logical operations
    "EQ",
    "NEQ",
    "GT",
    "GTE",
    "LT",
    "LTE",
    "And",
    "Or",
    "Not",
    "Between",
    "In",
    "Is",
    "Like",
    "ILike",
    # Arithmetic
    "Add",
    "Sub",
    "Mul",
    "Div",
    "Mod",
    "Neg",
    # Approved functions
    "Count",
    "Sum",
    "Avg",
    "Min",
    "Max",
    "Round",
    "Abs",
    "Coalesce",
    "Nullif",
    "Lower",
    "Upper",
    "Length",
    "Extract",
    "Var",
    "Case",
    "If",
    # Restricted type conversion
    "Cast",
    "DataType",
}

ALLOWED_CAST_TYPES = {
    "DATE",
    "INT",
    "INTEGER",
    "BIGINT",
    "SMALLINT",
    "DECIMAL",
    "NUMERIC",
    "TEXT",
}

ALLOWED_DATE_PARTS = {
    "YEAR",
    "MONTH",
    "DAY",
    "QUARTER",
    "WEEK",
    "DOW",
    "DOY",
}

ALLOWED_SELECT_ARGS = {
    "expressions",
    "distinct",
    "from",
    "from_",
    "joins",
    "where",
    "group",
    "having",
    "order",
    "limit",
}


class SQLValidationError(ValueError):
    """Raised when generated SQL violates our policy."""


def enforce_select_shape(tree: exp.Select) -> None:
    """Restrict SELECT queries to approved structures."""

    unexpected = {
        key
        for key, value in tree.args.items()
        if value and key not in ALLOWED_SELECT_ARGS
    }

    if unexpected:
        raise SQLValidationError("Unsupported SELECT clause.")

    joins = tree.args.get("joins") or []

    if len(joins) > MAX_JOINS:
        raise SQLValidationError("Too many joins.")

    for join in joins:
        kind = str(join.args.get("kind") or "").upper()

        method = str(join.args.get("method") or "").upper()

        if kind == "CROSS" or method == "NATURAL":
            raise SQLValidationError("Cartesian or natural joins are not allowed.")

        on_condition = join.args.get("on")
        using_columns = join.args.get("using")

        if on_condition is None and not using_columns:
            raise SQLValidationError("Joins require an explicit condition.")

    limit = tree.args.get("limit")

    if limit is not None:
        if not isinstance(limit, exp.Limit):
            raise SQLValidationError("Unsupported row limiting syntax.")

        if limit.args.get("limit_options"):
            raise SQLValidationError("Special LIMIT options are not allowed.")


def validate_sql(sql: str) -> str:

    sql = sql.strip()

    if not sql:
        raise SQLValidationError("SQL cannot be empty.")

    if len(sql) > MAX_SQL_LENGTH:
        raise SQLValidationError("SQL exceeds size limit.")

    # Parse the untrusted SQL into an AST.

    try:
        statements = sqlglot.parse(
            sql,
            read="postgres",
        )

    except SqlglotError as exc:
        raise SQLValidationError("SQL parsing failed.") from exc

    # Permit exactly one SQL statement.

    if len(statements) != 1:
        raise SQLValidationError("Exactly one SQL statement is permitted.")

    tree = statements[0]

    # Permit SELECT statements only.

    if not isinstance(tree, exp.Select):
        raise SQLValidationError("Only SELECT statements are permitted.")

    # Additional SELECT structure validation.

    enforce_select_shape(tree)

    # Validate every node in the AST.

    for node in tree.walk():
        node_name = type(node).__name__

        if node_name not in ALLOWED_NODES:
            raise SQLValidationError(f"Unsupported SQL construct: {node_name}")

        # Restrict type conversions.

        if isinstance(node, exp.DataType):
            data_type = node.sql(dialect="postgres").upper()

            if data_type not in ALLOWED_CAST_TYPES:
                raise SQLValidationError("Unsupported SQL data type.")

        # Restrict EXTRACT date components.

        if isinstance(node, exp.Var) and node.name.upper() not in ALLOWED_DATE_PARTS:
            raise SQLValidationError("Unsupported date component.")

    # Validate all referenced tables.

    tables = list(tree.find_all(exp.Table))

    if not tables:
        raise SQLValidationError("Query must reference a retail table.")

    for table in tables:
        if not isinstance(
            table.this,
            exp.Identifier,
        ):
            raise SQLValidationError("Table functions are not permitted.")

        if table.catalog:
            raise SQLValidationError("Catalog-qualified tables are not permitted.")

        if table.db != "retail":
            raise SQLValidationError("Only the retail schema is permitted.")

        if table.name not in ALLOWED_TABLES:
            raise SQLValidationError("Table is not permitted.")

    # Prevent unrestricted or excessively large results.

    limit = tree.args.get("limit")

    if limit is None:
        tree = tree.limit(MAX_RESULT_ROWS)

    else:
        value = limit.expression

        if not isinstance(value, exp.Literal):
            raise SQLValidationError("LIMIT must be a non-negative integer.")

        if value.is_string or not value.this.isdigit():
            raise SQLValidationError("LIMIT must be a non-negative integer.")

        row_limit = min(
            int(value.this),
            MAX_RESULT_ROWS,
        )

        tree = tree.limit(row_limit)

    # Reconstruct SQL from the validated AST.
    # Never execute the original untrusted SQL string.

    try:
        return tree.sql(
            dialect="postgres",
            comments=False,
            unsupported_level=sqlglot.ErrorLevel.RAISE,
        )

    except SqlglotError as exc:
        raise SQLValidationError("SQL generation failed.") from exc
