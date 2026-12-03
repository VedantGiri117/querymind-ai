import json
from decimal import Decimal

from app.db.readonly import readonly_engine
from app.ingestion.knowledge_loader import (
    BASE_DIR,
    load_knowledge,
)
from app.services.sql_executor import execute_sql

SOURCE_FILE = BASE_DIR / "data/knowledge/sql_examples.json"

OUTPUT_FILE = BASE_DIR / "data/knowledge/verified_sql_examples.json"


EXPECTED_RESULTS = {
    "example.customer_count": [
        (None, Decimal(2000)),
    ],
    "example.order_count": [
        (None, Decimal(10000)),
    ],
    "example.total_revenue": [
        (None, Decimal("116008349.20")),
    ],
    "example.top_states": [
        ("Uttar Pradesh", Decimal("17443143.60")),
        ("Tamil Nadu", Decimal("12786697.95")),
        ("Maharashtra", Decimal("12126939.10")),
        ("Rajasthan", Decimal("12110090.25")),
        ("Gujarat", Decimal("11288011.15")),
    ],
}


REFERENCE_QUERIES = {
    "example.upi_orders": """
        SELECT COUNT(*) AS value
        FROM retail.payments
        WHERE payment_status = 'paid'
        AND method_id IN (
            SELECT method_id
            FROM retail.payment_methods
            WHERE method_name = 'UPI'
        )
        AND order_id IN (
            SELECT order_id
            FROM retail.orders
            WHERE order_status = 'completed'
        )
    """,
    "example.financial_year": """
        SELECT SUM(amount) AS value
        FROM retail.payments
        WHERE payment_status = 'paid'
        AND order_id IN (
            SELECT order_id
            FROM retail.orders
            WHERE order_status = 'completed'
            AND order_date BETWEEN
                DATE '2025-04-01' AND DATE '2026-03-31'
        )
    """,
    "example.category_volume": """
        WITH product_totals AS (
            SELECT product_id, SUM(quantity) AS units
            FROM retail.order_items
            WHERE order_id IN (
                SELECT o.order_id
                FROM retail.orders o
                JOIN retail.payments p
                    ON o.order_id = p.order_id
                WHERE o.order_status = 'completed'
                AND p.payment_status = 'paid'
            )
            GROUP BY product_id
        )
        SELECT
            c.category_name AS label,
            SUM(pt.units) AS value
        FROM product_totals pt
        JOIN retail.products pr
            ON pt.product_id = pr.product_id
        JOIN retail.categories c
            ON pr.category_id = c.category_id
        GROUP BY c.category_name
        ORDER BY value DESC, label ASC
        LIMIT 5
    """,
    "example.product_revenue": """
        WITH product_totals AS (
            SELECT
                oi.product_id,
                SUM(
                    ROUND(
                        oi.quantity * oi.unit_price
                        * (100 - oi.discount_pct) / 100,
                        2
                    )
                ) AS revenue
            FROM retail.order_items oi
            WHERE EXISTS (
                SELECT 1
                FROM retail.orders o
                JOIN retail.payments p
                    ON o.order_id = p.order_id
                WHERE o.order_id = oi.order_id
                AND o.order_status = 'completed'
                AND p.payment_status = 'paid'
            )
            GROUP BY oi.product_id
        )
        SELECT
            pr.product_name AS label,
            pt.revenue AS value
        FROM product_totals pt
        JOIN retail.products pr
            ON pt.product_id = pr.product_id
        ORDER BY value DESC, label ASC
        LIMIT 5
    """,
}


def normalize_rows(rows):
    return [
        (
            row.get("label"),
            Decimal(str(row["value"])) if row["value"] is not None else None,
        )
        for row in rows
    ]


def get_reference_result(document_key):
    if document_key in EXPECTED_RESULTS:
        return EXPECTED_RESULTS[document_key]

    reference_sql = REFERENCE_QUERIES[document_key]

    with readonly_engine.connect() as conn:
        conn.exec_driver_sql("SET TRANSACTION READ ONLY")
        conn.exec_driver_sql("SET LOCAL statement_timeout = '5s'")

        result = conn.exec_driver_sql(reference_sql)

        return normalize_rows(result.mappings().all())


def verify_examples():
    documents = load_knowledge(SOURCE_FILE)

    verified_documents = []

    for document in documents:
        if document.document_type != "sql_example":
            raise ValueError("Expected a SQL example.")

        metadata = document.metadata.model_dump()

        sql = metadata.get("sql")
        question = metadata.get("question")

        if not isinstance(sql, str) or not sql.strip():
            raise ValueError("Example SQL is missing.")

        if not isinstance(question, str) or not question.strip():
            raise ValueError("Example question is missing.")

        execution = execute_sql(sql)

        actual = normalize_rows(execution["rows"])

        expected = get_reference_result(document.document_key)

        if actual != expected:
            raise RuntimeError(
                f"Verification failed: "
                f"{document.document_key}\n"
                f"Expected: {expected}\n"
                f"Actual: {actual}"
            )

        record = document.model_dump(mode="json")

        record["metadata"]["verified"] = True

        record["metadata"]["verification_method"] = "reference_result_comparison"

        verified_documents.append(record)

        print(f"PASS: {document.document_key}")
        print(f"Result: {actual}")
        print("-" * 50)

    temporary_file = OUTPUT_FILE.with_suffix(".tmp")

    temporary_file.write_text(
        json.dumps(
            verified_documents,
            indent=4,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )

    temporary_file.replace(OUTPUT_FILE)

    print(f"Verified examples: {len(verified_documents)}/{len(documents)}")

    print(f"Saved: {OUTPUT_FILE.name}")


if __name__ == "__main__":
    verify_examples()
