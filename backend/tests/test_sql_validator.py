import unittest

from app.security.sql_validator import (
    SQLValidationError,
    validate_sql,
)


class TestSQLValidator(unittest.TestCase):
    def test_simple_select(self):
        sql = "SELECT COUNT(*) FROM retail.customers"

        result = validate_sql(sql)

        self.assertIn("LIMIT 200", result)

    def test_preserve_small_limit(self):
        sql = "SELECT * FROM retail.products LIMIT 10"

        result = validate_sql(sql)

        self.assertIn("LIMIT 10", result)

    def test_cap_large_limit(self):
        sql = "SELECT * FROM retail.products LIMIT 10000"

        result = validate_sql(sql)

        self.assertIn("LIMIT 200", result)

    def test_aggregation(self):
        sql = """
        SELECT SUM(p.amount)
        FROM retail.payments p
        WHERE p.payment_status = 'paid'
        """

        result = validate_sql(sql)

        self.assertIn("SUM", result)

    def test_hinglish_generated_sql(self):
        sql = """
        SELECT SUM(p.amount) AS total_sales
        FROM retail.orders o
        JOIN retail.payments p
            ON o.order_id = p.order_id
        JOIN retail.customers c
            ON o.customer_id = c.customer_id
        JOIN retail.cities ci
            ON c.city_id = ci.city_id
        JOIN retail.states s
            ON ci.state_id = s.state_id
        WHERE (
            s.state_name ILIKE '%Uttar Pradesh%'
            OR s.state_code ILIKE 'UP'
        )
        AND EXTRACT(YEAR FROM o.order_date) = 2025
        AND o.order_status = 'completed'
        AND p.payment_status = 'paid'
        """

        result = validate_sql(sql)

        self.assertIn("LIMIT 200", result)

    def test_delete_blocked(self):
        with self.assertRaises(SQLValidationError):
            validate_sql("DELETE FROM retail.orders")

    def test_drop_blocked(self):
        with self.assertRaises(SQLValidationError):
            validate_sql("DROP TABLE retail.customers")

    def test_update_blocked(self):
        with self.assertRaises(SQLValidationError):
            validate_sql("UPDATE retail.products SET price = 0")

    def test_multiple_statements_blocked(self):
        with self.assertRaises(SQLValidationError):
            validate_sql("SELECT * FROM retail.orders; DELETE FROM retail.orders;")

    def test_system_catalog_blocked(self):
        with self.assertRaises(SQLValidationError):
            validate_sql("SELECT * FROM pg_catalog.pg_tables")

    def test_unknown_table_blocked(self):
        with self.assertRaises(SQLValidationError):
            validate_sql("SELECT * FROM retail.unknown_table")

    def test_unqualified_table_blocked(self):
        with self.assertRaises(SQLValidationError):
            validate_sql("SELECT * FROM customers")

    def test_sleep_function_blocked(self):
        with self.assertRaises(SQLValidationError):
            validate_sql("SELECT pg_sleep(60) FROM retail.orders")

    def test_select_into_blocked(self):
        with self.assertRaises(SQLValidationError):
            validate_sql("SELECT * INTO new_table FROM retail.orders")

    def test_locking_query_blocked(self):
        with self.assertRaises(SQLValidationError):
            validate_sql("SELECT * FROM retail.orders FOR UPDATE")

    def test_cte_blocked_for_now(self):
        with self.assertRaises(SQLValidationError):
            validate_sql(
                "WITH data AS (SELECT * FROM retail.orders) SELECT * FROM data"
            )

    def test_malformed_sql_blocked(self):
        with self.assertRaises(SQLValidationError):
            validate_sql("SELECT (")

    def test_empty_sql_blocked(self):
        with self.assertRaises(SQLValidationError):
            validate_sql("")


if __name__ == "__main__":
    unittest.main()
