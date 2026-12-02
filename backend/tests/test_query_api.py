import unittest
from unittest.mock import patch

from app.main import app
from app.security.sql_validator import SQLValidationError
from app.services.sql_executor import SQLExecutionError
from fastapi.testclient import TestClient


class TestQueryAPI(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def tearDown(self):
        self.client.close()

    def test_root_endpoint(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)

    def test_query_endpoint_registered(self):
        response = self.client.get("/openapi.json")

        self.assertEqual(response.status_code, 200)
        self.assertIn("/query", response.json()["paths"])

    @patch("app.api.query.run_query")
    def test_successful_query(self, mock_query):
        mock_query.return_value = {
            "status": "success",
            "execution": {
                "columns": ["total_customers"],
                "rows": [{"total_customers": 2000}],
                "row_count": 1,
            },
        }

        response = self.client.post(
            "/query",
            json={
                "question": "How many customers?",
                "allow_fallback": False,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["answer"],
            "Total customers: 2000",
        )

        mock_query.assert_called_once_with(
            question="How many customers?",
            allow_fallback=False,
        )

    @patch("app.api.query.run_query")
    def test_empty_question(self, mock_query):
        response = self.client.post(
            "/query",
            json={"question": "   "},
        )

        self.assertEqual(response.status_code, 422)
        mock_query.assert_not_called()

    @patch("app.api.query.run_query")
    def test_missing_question(self, mock_query):
        response = self.client.post("/query", json={})

        self.assertEqual(response.status_code, 422)
        mock_query.assert_not_called()

    @patch("app.api.query.run_query")
    def test_question_length(self, mock_query):
        response = self.client.post(
            "/query",
            json={"question": "a" * 1001},
        )

        self.assertEqual(response.status_code, 422)
        mock_query.assert_not_called()

    @patch("app.api.query.run_query")
    def test_unsupported_question(self, mock_query):
        mock_query.return_value = {
            "status": "unsupported",
            "sql": "",
            "execution": None,
            "explanation": "Data modification is not allowed.",
        }

        response = self.client.post(
            "/query",
            json={"question": "Delete all orders."},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["status"],
            "unsupported",
        )
        self.assertIsNone(response.json()["execution"])

    @patch("app.api.query.run_query")
    def test_clarification_required(self, mock_query):
        mock_query.return_value = {
            "status": "clarification_required",
            "sql": "",
            "execution": None,
            "explanation": "Revenue or quantity sold?",
        }

        response = self.client.post(
            "/query",
            json={"question": "Which product is best?"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["status"],
            "clarification_required",
        )

    @patch("app.api.query.run_query")
    def test_unsafe_sql_rejected(self, mock_query):
        mock_query.side_effect = SQLValidationError("Unsafe SQL")

        response = self.client.post(
            "/query",
            json={"question": "Show orders"},
        )

        self.assertEqual(response.status_code, 422)

    @patch("app.api.query.run_query")
    def test_database_execution_failure(self, mock_query):
        mock_query.side_effect = SQLExecutionError("Internal database error")

        response = self.client.post(
            "/query",
            json={"question": "Show orders"},
        )

        self.assertEqual(response.status_code, 500)
        self.assertEqual(
            response.json()["detail"],
            "Unable to execute the generated query.",
        )


if __name__ == "__main__":
    unittest.main()
