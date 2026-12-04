import hashlib
import json
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path
from time import perf_counter

from app.db.readonly import readonly_engine
from app.evaluation.reference_queries import REFERENCE_QUERIES
from app.evaluation.validate_dataset import validate_dataset

BASE_DIR = Path(__file__).resolve().parents[3]

DATASET_PATH = BASE_DIR / "evaluation" / "datasets" / "retail_eval_v1.json"

OUTPUT_PATH = BASE_DIR / "evaluation" / "references" / "reference_results_v1.json"


def serialize_value(value):
    """Preserve exact PostgreSQL numerical values."""

    if isinstance(value, Decimal):
        return str(value)

    if isinstance(value, (date, datetime)):
        return value.isoformat()

    return value


def validate_reference_coverage(questions: list) -> None:
    """Ensure every analytical question has one reference."""

    expected_ids = {
        item["id"] for item in questions if item["expected_status"] == "success"
    }

    reference_ids = set(REFERENCE_QUERIES)

    missing = expected_ids - reference_ids
    unexpected = reference_ids - expected_ids

    if missing or unexpected:
        raise ValueError(
            f"Reference coverage mismatch. "
            f"Missing: {sorted(missing)}, "
            f"Unexpected: {sorted(unexpected)}"
        )


def validate_reference_columns(
    question: dict,
    columns: list[str],
) -> None:

    expected = question["expected_columns"]

    if columns != expected:
        raise ValueError(
            f"{question['id']}: Expected columns {expected}, received {columns}"
        )


def verify_entities(connection) -> None:
    """Prevent incorrect references caused by missing aliases."""

    checks = {
        "Bengaluru": """
            SELECT COUNT(*)
            FROM retail.cities
            WHERE LOWER(city_name) = 'bengaluru'
        """,
        "COD": """
            SELECT COUNT(*)
            FROM retail.payment_methods
            WHERE LOWER(method_name) IN (
                'cod',
                'cash on delivery',
                'cash on delivery (cod)'
            )
        """,
        "Delhi": """
            SELECT COUNT(*)
            FROM retail.states
            WHERE state_name = 'Delhi'
        """,
        "Rajasthan": """
            SELECT COUNT(*)
            FROM retail.states
            WHERE state_name = 'Rajasthan'
        """,
        "Gujarat": """
            SELECT COUNT(*)
            FROM retail.states
            WHERE state_name = 'Gujarat'
        """,
        "Maharashtra": """
            SELECT COUNT(*)
            FROM retail.states
            WHERE state_name = 'Maharashtra'
        """,
        "Furniture": """
            SELECT COUNT(*)
            FROM retail.categories
            WHERE category_name = 'Furniture'
        """,
    }

    for entity, sql in checks.items():
        count = connection.exec_driver_sql(sql).scalar_one()

        if count != 1:
            raise ValueError(f"Expected exactly one match for {entity}, found {count}.")


def verify_reference_totals(
    connection,
    references: dict,
) -> dict:
    """Cross-check grouped reference results."""

    # Q06: category product counts must add up
    # to the total catalogue product count.

    catalogue_count = connection.exec_driver_sql(
        "SELECT COUNT(*) FROM retail.products"
    ).scalar_one()

    category_count = sum(row["product_count"] for row in references["Q06"]["rows"])

    if category_count != catalogue_count:
        raise ValueError("Q06 catalogue count cross-check failed.")

    # Q13: monthly revenue must add up to
    # independently calculated annual revenue.

    annual_revenue = connection.exec_driver_sql(
        """
        SELECT SUM(p.amount)
        FROM retail.payments p
        JOIN retail.orders o
            ON p.order_id = o.order_id
        WHERE o.order_status = 'completed'
          AND p.payment_status = 'paid'
          AND o.order_date >= DATE '2024-01-01'
          AND o.order_date < DATE '2025-01-01'
        """
    ).scalar_one()

    monthly_revenue = sum(
        (Decimal(row["total_revenue"]) for row in references["Q13"]["rows"]),
        Decimal(0),
    )

    if monthly_revenue != annual_revenue:
        raise ValueError("Q13 monthly revenue cross-check failed.")

    # Q11: category-level discounted revenue
    # must reconcile with order-level payments.

    maharashtra_revenue = connection.exec_driver_sql(
        """
        SELECT SUM(p.amount)
        FROM retail.payments p
        JOIN retail.orders o
            ON p.order_id = o.order_id
        JOIN retail.customers c
            ON o.customer_id = c.customer_id
        JOIN retail.cities ci
            ON c.city_id = ci.city_id
        JOIN retail.states s
            ON ci.state_id = s.state_id
        WHERE s.state_name = 'Maharashtra'
          AND o.order_status = 'completed'
          AND p.payment_status = 'paid'
          AND o.order_date >= DATE '2024-04-01'
          AND o.order_date < DATE '2025-04-01'
        """
    ).scalar_one()

    category_revenue = sum(
        (Decimal(row["total_revenue"]) for row in references["Q11"]["rows"]),
        Decimal(0),
    )

    if category_revenue != maharashtra_revenue:
        raise ValueError("Q11 category revenue cross-check failed.")

    return {
        "catalogue_count": "passed",
        "monthly_revenue_reconciliation": "passed",
        "category_revenue_reconciliation": "passed",
    }


def generate_references() -> dict:

    started_at = perf_counter()

    validate_dataset(DATASET_PATH)

    dataset_bytes = DATASET_PATH.read_bytes()
    dataset = json.loads(dataset_bytes)

    questions = dataset["questions"]

    validate_reference_coverage(questions)

    references = {}

    with readonly_engine.connect() as connection:
        # All reference queries use a consistent
        # PostgreSQL transaction snapshot.

        connection.exec_driver_sql(
            "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"
        )

        connection.exec_driver_sql("SET LOCAL statement_timeout = '5s'")

        connection.exec_driver_sql("SET LOCAL lock_timeout = '2s'")

        connection.exec_driver_sql("SET LOCAL search_path = pg_catalog, retail")

        database_user = connection.exec_driver_sql("SELECT CURRENT_USER").scalar_one()

        readonly_status = connection.exec_driver_sql(
            "SHOW transaction_read_only"
        ).scalar_one()

        if readonly_status != "on":
            raise RuntimeError("Reference generation must be read-only.")

        verify_entities(connection)

        print(f"Database user: {database_user}")
        print(f"Read-only transaction: {readonly_status}")
        print("Reference entity checks: passed")
        print()

        for question in questions:
            question_id = question["id"]

            if question["expected_status"] != "success":
                continue

            sql = REFERENCE_QUERIES[question_id].strip()

            query_started_at = perf_counter()

            result = connection.exec_driver_sql(sql)

            columns = list(result.keys())

            validate_reference_columns(
                question,
                columns,
            )

            rows = [
                {
                    column: serialize_value(value)
                    for column, value in zip(
                        columns,
                        record,
                        strict=True,
                    )
                }
                for record in result
            ]

            execution_seconds = round(
                perf_counter() - query_started_at,
                6,
            )

            references[question_id] = {
                "question": question["question"],
                "difficulty": question["difficulty"],
                "language": question["language"],
                "expected_status": "success",
                "reference_sql": sql,
                "columns": columns,
                "rows": rows,
                "row_count": len(rows),
                "order_sensitive": question["order_sensitive"],
                "execution_seconds": execution_seconds,
            }

            print(
                f"{question_id} | "
                f"{question['difficulty']:6} | "
                f"{len(rows):3} rows | "
                f"{execution_seconds:.6f} s"
            )

            if len(rows) == 1:
                print(f"    {rows[0]}")

        cross_checks = verify_reference_totals(
            connection,
            references,
        )

    behavioural = [
        {
            "id": item["id"],
            "question": item["question"],
            "expected_status": item["expected_status"],
        }
        for item in questions
        if item["expected_status"] != "success"
    ]

    output = {
        "dataset_name": dataset["dataset_name"],
        "dataset_version": dataset["version"],
        "dataset_sha256": hashlib.sha256(dataset_bytes).hexdigest(),
        "generated_at": datetime.now(UTC).isoformat(),
        "database_schema": "retail",
        "database_user": database_user,
        "analytical_reference_count": len(references),
        "behavioural_question_count": len(behavioural),
        "gemini_requests": 0,
        "cross_checks": cross_checks,
        "references": references,
        "behavioural_expectations": behavioural,
        "generation_seconds": round(
            perf_counter() - started_at,
            6,
        ),
    }

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Write atomically to avoid incomplete JSON files.

    temporary_path = OUTPUT_PATH.with_suffix(".json.tmp")

    temporary_path.write_text(
        json.dumps(
            output,
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        )
        + "\n",
        encoding="utf-8",
    )

    temporary_path.replace(OUTPUT_PATH)

    return output


if __name__ == "__main__":
    output = generate_references()

    print()
    print("=" * 60)
    print("REFERENCE GENERATION COMPLETE")
    print("=" * 60)

    print(
        "Analytical references:",
        output["analytical_reference_count"],
    )

    print(
        "Behavioural expectations:",
        output["behavioural_question_count"],
    )

    print("Gemini requests:", output["gemini_requests"])
    print("Cross-checks:", output["cross_checks"])
    print("Saved to:", OUTPUT_PATH)
    print("Total seconds:", output["generation_seconds"])
