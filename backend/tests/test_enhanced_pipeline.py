import json
import unittest
from unittest.mock import patch

from app.main import app
from app.security.sql_validator import SQLValidationError
from app.services.enhanced_pipeline import (
    run_enhanced_query,
)
from fastapi.testclient import TestClient


def make_context():
    return {
        "question": "Count customers",
        "system_prompt": "Generate safe SQL.",
        "prompt_characters": 18,
        "context_seconds": 0.5,
        "entity_linking": {
            "entities": [],
            "entity_count": 0,
        },
        "schema_linking": {
            "intent": "customer_count",
            "original_table_count": 9,
            "selected_table_count": 1,
            "original_column_count": 34,
            "selected_column_count": 4,
            "table_reduction_pct": 88.89,
            "used_full_schema_fallback": False,
            "fallback_reason": None,
            "join_plan": {
                "selected_tables": ["retail.customers"],
                "bridge_tables": [],
                "excluded_tables": [],
                "joins": [],
            },
        },
        "retrieved_context": {
            "embedding_model": "test-embedding",
            "embedding_dimensions": 768,
            "embedding_requests": 1,
            "embedding_seconds": 0.4,
            "retrieval_seconds": 0.01,
            "total_seconds": 0.41,
        },
        "compatible_context": {
            "knowledge": [],
            "examples": [],
            "knowledge_count": 0,
            "examples_count": 0,
        },
        "original_document_count": 8,
        "selected_document_count": 0,
        "excluded_document_count": 8,
    }


def make_response(status="success"):
    sql = "SELECT COUNT(*) FROM retail.customers" if status == "success" else ""

    return {
        "text": json.dumps(
            {
                "status": status,
                "sql": sql,
                "explanation": "Test response.",
            }
        ),
        "model": "test-model",
        "fallback_used": False,
        "latency_seconds": 0.8,
        "input_tokens": 100,
        "output_tokens": 20,
        "total_tokens": 120,
    }


def make_result(status="success", corrected=False):
    extra_input = 70 if corrected else 0
    extra_output = 10 if corrected else 0

    return {
        "status": status,
        "sql": ("SELECT COUNT(*) FROM retail.customers" if status == "success" else ""),
        "explanation": "Test result.",
        "execution": {
            "columns": ["value"],
            "rows": [{"value": 2000}],
            "row_count": 1,
        }
        if status == "success"
        else None,
        "correction": {
            "attempted": corrected,
            "attempts": int(corrected),
            "successful": corrected,
            "fallback_used": False,
            "input_tokens": extra_input,
            "output_tokens": extra_output,
            "total_tokens": extra_input + extra_output,
            "latency_seconds": 0.5 if corrected else 0.0,
        },
    }


class TestEnhancedPipeline(unittest.TestCase):
    @patch("app.services.enhanced_pipeline.execute_with_correction")
    @patch("app.services.enhanced_pipeline.generate_text")
    @patch("app.services.enhanced_pipeline.prepare_enhanced_context")
    def test_successful_pipeline(self, prepare, generate, execute):
        prepare.return_value = make_context()
        generate.return_value = make_response()
        execute.return_value = make_result()

        result = run_enhanced_query(
            "Count customers",
            allow_fallback=False,
        )

        self.assertEqual(result["mode"], "enhanced")
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["total_tokens"], 120)

        self.assertEqual(
            result["schema_linking"]["selected_table_count"],
            1,
        )

        prepare.assert_called_once()
        generate.assert_called_once()
        execute.assert_called_once()

    @patch("app.services.enhanced_pipeline.execute_with_correction")
    @patch("app.services.enhanced_pipeline.generate_text")
    @patch("app.services.enhanced_pipeline.prepare_enhanced_context")
    def test_combined_correction_tokens(self, prepare, generate, execute):
        prepare.return_value = make_context()
        generate.return_value = make_response()
        execute.return_value = make_result(corrected=True)

        result = run_enhanced_query("Count customers")

        self.assertEqual(result["input_tokens"], 170)
        self.assertEqual(result["output_tokens"], 30)
        self.assertEqual(result["total_tokens"], 200)

        self.assertTrue(result["correction"]["successful"])

    @patch("app.services.enhanced_pipeline.execute_with_correction")
    @patch("app.services.enhanced_pipeline.generate_text")
    @patch("app.services.enhanced_pipeline.prepare_enhanced_context")
    def test_unsupported_pipeline(self, prepare, generate, execute):
        prepare.return_value = make_context()

        generate.return_value = make_response(status="unsupported")

        execute.return_value = make_result(status="unsupported")

        result = run_enhanced_query("Count customers")

        self.assertEqual(result["status"], "unsupported")
        self.assertIsNone(result["execution"])

        generation = execute.call_args.kwargs["generation"]

        self.assertEqual(generation.status, "unsupported")


class TestEnhancedAPI(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def tearDown(self):
        self.client.close()

    @patch("app.api.query.run_enhanced_query")
    @patch("app.api.query.run_rag_query")
    @patch("app.api.query.run_query")
    def test_enhanced_mode(self, baseline, rag, enhanced):
        enhanced.return_value = make_result()

        response = self.client.post(
            "/query",
            json={
                "question": "Count customers",
                "mode": "enhanced",
                "allow_fallback": False,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["mode"], "enhanced")

        enhanced.assert_called_once_with(
            question="Count customers",
            allow_fallback=False,
        )

        baseline.assert_not_called()
        rag.assert_not_called()

    @patch("app.api.query.run_enhanced_query")
    def test_enhanced_security_error(self, enhanced):
        enhanced.side_effect = SQLValidationError("Unsafe SQL.")

        response = self.client.post(
            "/query",
            json={
                "question": "Delete customers",
                "mode": "enhanced",
            },
        )

        self.assertEqual(response.status_code, 422)

    @patch("app.api.query.run_enhanced_query")
    def test_enhanced_unsupported(self, enhanced):
        enhanced.return_value = make_result(status="unsupported")

        response = self.client.post(
            "/query",
            json={
                "question": "Show profit",
                "mode": "enhanced",
            },
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.json()["status"],
            "unsupported",
        )

        self.assertIsNone(response.json()["execution"])


if __name__ == "__main__":
    unittest.main()
