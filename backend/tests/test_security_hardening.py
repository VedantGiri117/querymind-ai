import unittest
from types import SimpleNamespace
from unittest.mock import patch

import httpx
from app.main import app
from app.security.request_guard import QueryGuard
from app.security.sql_validator import (
    SQLValidationError,
    validate_sql,
)
from fastapi import HTTPException
from fastapi.testclient import TestClient


class TestSQLHardening(unittest.TestCase):
    def test_valid_analytical_queries(self):

        queries = [
            """
            SELECT COUNT(*)
            FROM retail.customers
            """,
            """
            SELECT COUNT(*)
            FROM retail.customers c
            JOIN retail.cities ci
                ON c.city_id = ci.city_id
            """,
            """
            SELECT MIN(price), MAX(price)
            FROM retail.products
            LIMIT 5
            """,
        ]

        for sql in queries:
            with self.subTest(sql=sql):
                self.assertIsInstance(
                    validate_sql(sql),
                    str,
                )

    def test_prohibited_query_structures(self):

        queries = [
            """
            SELECT *
            FROM retail.customers
            CROSS JOIN retail.orders
            """,
            """
            SELECT *
            FROM retail.customers, retail.orders
            """,
            """
            SELECT *
            FROM retail.customers
            NATURAL JOIN retail.orders
            """,
            """
            SELECT *
            FROM retail.customers
            LIMIT 5 OFFSET 10
            """,
            """
            SELECT *
            FROM knowledge.documents
            """,
            """
            SELECT *
            FROM pg_catalog.pg_tables
            """,
            """
            SELECT *
            INTO retail.customer_backup
            FROM retail.customers
            """,
            """
            SELECT *
            FROM retail.customers
            FOR UPDATE
            """,
            """
            SELECT *
            FROM retail.customers
            UNION
            SELECT *
            FROM retail.customers
            """,
            """
            SELECT *
            FROM retail.customers
            LIMIT ALL
            """,
        ]

        for sql in queries:
            with self.subTest(sql=sql):  # noqa: SIM117
                with self.assertRaises(SQLValidationError):
                    validate_sql(sql)


class TestQueryGuard(unittest.TestCase):
    def test_request_budget(self):

        guard = QueryGuard(
            max_requests=2,
            max_concurrent=1,
        )

        for _ in range(2):
            guard.acquire()
            guard.release()

        with self.assertRaises(HTTPException) as error:
            guard.acquire()

        self.assertEqual(
            error.exception.status_code,
            429,
        )

        self.assertIn(
            "Retry-After",
            error.exception.headers,
        )

    def test_sliding_window_expiration(self):

        with patch("app.security.request_guard.monotonic") as clock:
            clock.return_value = 100

            guard = QueryGuard(
                max_requests=1,
                window_seconds=60,
            )

            guard.acquire()
            guard.release()

            clock.return_value = 159

            with self.assertRaises(HTTPException):
                guard.acquire()

            clock.return_value = 160

            guard.acquire()
            guard.release()

            self.assertEqual(
                guard.status()["recent_requests"],
                1,
            )

    def test_concurrency_limit(self):

        guard = QueryGuard(
            max_concurrent=2,
        )

        guard.acquire()
        guard.acquire()

        with self.assertRaises(HTTPException) as error:
            guard.acquire()

        self.assertEqual(
            error.exception.status_code,
            503,
        )

        self.assertEqual(
            guard.status()["active_queries"],
            2,
        )

        guard.release()
        guard.acquire()

        guard.release()
        guard.release()

        self.assertEqual(
            guard.status()["active_queries"],
            0,
        )

    def test_disabled_guard(self):

        guard = QueryGuard(max_requests=1)

        with (
            patch(
                "app.security.request_guard.settings",
                SimpleNamespace(query_guard_enabled=False),
            ),
            patch(
                "app.security.request_guard.query_guard",
                guard,
            ),
            patch(
                "app.api.query.run_query",
                return_value={
                    "status": "unsupported",
                    "explanation": "Test response",
                    "sql": "",
                    "execution": None,
                },
            ),
        ):
            client = TestClient(app)

            for _ in range(2):
                result = client.post(
                    "/query",
                    json={"question": "Test question"},
                )

                self.assertEqual(
                    result.status_code,
                    200,
                )

        self.assertEqual(
            guard.status()["recent_requests"],
            0,
        )

    def test_enabled_guard_and_slot_release(self):

        guard = QueryGuard(max_requests=1)

        with (
            patch(
                "app.security.request_guard.settings",
                SimpleNamespace(query_guard_enabled=True),
            ),
            patch(
                "app.security.request_guard.query_guard",
                guard,
            ),
            patch(
                "app.api.query.run_query",
                side_effect=RuntimeError("Simulated failure"),
            ) as pipeline,
        ):
            client = TestClient(app)

            first = client.post(
                "/query",
                json={"question": "Test question"},
            )

            self.assertEqual(first.status_code, 502)

            self.assertEqual(
                guard.status()["active_queries"],
                0,
            )

            second = client.post(
                "/query",
                json={"question": "Test question"},
            )

            self.assertEqual(second.status_code, 429)

            self.assertEqual(
                pipeline.call_count,
                1,
            )


class TestNetworkErrorHandling(unittest.TestCase):
    @patch("app.api.query.run_query")
    def test_timeout_response(self, pipeline):

        pipeline.side_effect = httpx.ReadTimeout("Simulated timeout")

        result = TestClient(app).post(
            "/query",
            json={"question": "Test question"},
        )

        self.assertEqual(
            result.status_code,
            504,
        )

    @patch("app.api.query.run_query")
    def test_transport_error_response(self, pipeline):

        pipeline.side_effect = httpx.ConnectError("Simulated connection failure")

        result = TestClient(app).post(
            "/query",
            json={"question": "Test question"},
        )

        self.assertEqual(
            result.status_code,
            503,
        )


if __name__ == "__main__":
    unittest.main()
