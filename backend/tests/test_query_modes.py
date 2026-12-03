import unittest
from unittest.mock import patch

from app.main import app
from app.security.sql_validator import SQLValidationError
from fastapi.testclient import TestClient


class TestQueryModes(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def tearDown(self):
        self.client.close()

    @staticmethod
    def successful_result():
        return {
            "status": "success",
            "execution": {
                "columns": ["total_customers"],
                "rows": [{"total_customers": 2000}],
                "row_count": 1,
            },
        }

    @patch("app.api.query.run_rag_query")
    @patch("app.api.query.run_query")
    def test_default_baseline(self, baseline, rag):
        baseline.return_value = self.successful_result()

        response = self.client.post(
            "/query",
            json={"question": "Count customers"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["mode"], "baseline")
        self.assertIsNone(response.json()["retrieval"])

        baseline.assert_called_once_with(
            question="Count customers",
            allow_fallback=True,
        )

        rag.assert_not_called()

    @patch("app.api.query.run_rag_query")
    @patch("app.api.query.run_query")
    def test_explicit_baseline(self, baseline, rag):
        baseline.return_value = self.successful_result()

        response = self.client.post(
            "/query",
            json={
                "question": "Count customers",
                "mode": "baseline",
                "allow_fallback": False,
            },
        )

        self.assertEqual(response.status_code, 200)

        baseline.assert_called_once_with(
            question="Count customers",
            allow_fallback=False,
        )

        rag.assert_not_called()

    @patch("app.api.query.run_rag_query")
    @patch("app.api.query.run_query")
    def test_rag_mode(self, baseline, rag):
        result = self.successful_result()

        result["retrieval"] = {
            "knowledge_count": 5,
            "examples_count": 3,
        }

        rag.return_value = result

        response = self.client.post(
            "/query",
            json={
                "question": "Count customers",
                "mode": "rag",
                "allow_fallback": False,
            },
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertEqual(data["mode"], "rag")
        self.assertEqual(data["retrieval"]["knowledge_count"], 5)

        rag.assert_called_once_with(
            question="Count customers",
            allow_fallback=False,
        )

        baseline.assert_not_called()

    @patch("app.api.query.run_rag_query")
    @patch("app.api.query.run_query")
    def test_invalid_mode(self, baseline, rag):
        response = self.client.post(
            "/query",
            json={
                "question": "Count customers",
                "mode": "invalid",
            },
        )

        self.assertEqual(response.status_code, 422)

        baseline.assert_not_called()
        rag.assert_not_called()

    @patch("app.api.query.run_rag_query")
    def test_rag_unsupported(self, rag):
        rag.return_value = {
            "status": "unsupported",
            "sql": "",
            "explanation": "Data modification is prohibited.",
            "execution": None,
        }

        response = self.client.post(
            "/query",
            json={
                "question": "Delete customers",
                "mode": "rag",
            },
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertEqual(data["status"], "unsupported")
        self.assertIsNone(data["execution"])

    @patch("app.api.query.run_rag_query")
    def test_rag_unsafe_sql(self, rag):
        rag.side_effect = SQLValidationError("Unsafe SQL")

        response = self.client.post(
            "/query",
            json={
                "question": "Show customers",
                "mode": "rag",
            },
        )

        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
