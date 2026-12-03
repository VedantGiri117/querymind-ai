import json
import unittest
from unittest.mock import patch

from app.models.sql_generation import SQLGeneration
from app.security.sql_validator import SQLValidationError
from app.services.sql_correction import (
    execute_with_correction,
    extract_sqlstate,
    get_correction_reason,
)
from app.services.sql_executor import SQLExecutionError
from sqlalchemy.exc import ProgrammingError


def make_database_error(sqlstate):
    original = RuntimeError("Private database diagnostic.")

    original.sqlstate = sqlstate

    database_error = ProgrammingError(
        None,
        None,
        original,
    )

    error = SQLExecutionError("Database query execution failed.")

    error.__cause__ = database_error

    return error


def make_generation(
    sql="SELECT COUNT(*) FROM retail.customers",
    status="success",
):
    return SQLGeneration(
        status=status,
        sql=sql,
        explanation="Test generation.",
    )


def make_ai_response(
    sql="SELECT COUNT(*) FROM retail.customers",
    status="success",
):
    return {
        "text": json.dumps(
            {
                "status": status,
                "sql": sql,
                "explanation": "Corrected SQL.",
            }
        ),
        "model": "test-model",
        "fallback_used": False,
        "input_tokens": 100,
        "output_tokens": 20,
        "total_tokens": 120,
        "latency_seconds": 0.5,
    }


class TestSQLCorrection(unittest.TestCase):
    def setUp(self):
        self.question = "How many customers?"

        self.prompt = "Generate read-only SQL."

        self.generation = make_generation(
            "SELECT COUNT(customer_ids) FROM retail.customers"
        )

        self.execution = {
            "columns": ["value"],
            "rows": [{"value": 2000}],
            "row_count": 1,
        }

    def run_correction(self, generation=None):
        return execute_with_correction(
            question=self.question,
            generation=generation or self.generation,
            system_prompt=self.prompt,
            allow_fallback=False,
        )

    def test_extract_sqlstate(self):
        error = make_database_error("42703")

        self.assertEqual(
            extract_sqlstate(error),
            "42703",
        )

    def test_non_correctable_errors(self):
        for code in [
            "42501",
            "25006",
            "57014",
            "08006",
        ]:
            with self.subTest(sqlstate=code):
                error = make_database_error(code)

                self.assertIsNone(get_correction_reason(error))

    @patch("app.services.sql_correction.generate_text")
    @patch("app.services.sql_correction.execute_sql")
    def test_success_without_correction(self, execute, generate):
        execute.return_value = self.execution

        result = self.run_correction()

        self.assertFalse(result["correction"]["attempted"])

        execute.assert_called_once()

        generate.assert_not_called()

    @patch("app.services.sql_correction.generate_text")
    @patch("app.services.sql_correction.execute_sql")
    def test_successful_correction(self, execute, generate):
        execute.side_effect = [
            make_database_error("42703"),
            self.execution,
        ]

        generate.return_value = make_ai_response()

        result = self.run_correction()

        self.assertTrue(result["correction"]["successful"])

        self.assertEqual(
            result["correction"]["attempts"],
            1,
        )

        self.assertEqual(execute.call_count, 2)

        generate.assert_called_once()

        payload = generate.call_args.kwargs["prompt"]

        self.assertIn("42703", payload)

        self.assertNotIn(
            "Private database diagnostic.",
            payload,
        )

    @patch("app.services.sql_correction.generate_text")
    @patch("app.services.sql_correction.execute_sql")
    def test_security_violation_not_corrected(self, execute, generate):
        execute.side_effect = SQLValidationError("Unsafe SQL.")

        with self.assertRaises(SQLValidationError):
            self.run_correction()

        generate.assert_not_called()

    @patch("app.services.sql_correction.generate_text")
    @patch("app.services.sql_correction.execute_sql")
    def test_permission_error_not_corrected(self, execute, generate):
        execute.side_effect = make_database_error("42501")

        with self.assertRaises(SQLExecutionError):
            self.run_correction()

        generate.assert_not_called()

    @patch("app.services.sql_correction.generate_text")
    @patch("app.services.sql_correction.execute_sql")
    def test_second_failure_stops(self, execute, generate):
        execute.side_effect = [
            make_database_error("42703"),
            make_database_error("42703"),
        ]

        generate.return_value = make_ai_response()

        with self.assertRaises(SQLExecutionError):
            self.run_correction()

        self.assertEqual(execute.call_count, 2)

        generate.assert_called_once()

    @patch("app.services.sql_correction.generate_text")
    @patch("app.services.sql_correction.execute_sql")
    def test_corrected_sql_revalidated(self, execute, generate):
        execute.side_effect = [
            make_database_error("42703"),
            SQLValidationError("Unsafe corrected SQL."),
        ]

        generate.return_value = make_ai_response("DELETE FROM retail.customers")

        with self.assertRaises(SQLValidationError):
            self.run_correction()

        self.assertEqual(execute.call_count, 2)

        generate.assert_called_once()

    @patch("app.services.sql_correction.generate_text")
    @patch("app.services.sql_correction.execute_sql")
    def test_unsupported_generation(self, execute, generate):
        generation = make_generation(
            sql="",
            status="unsupported",
        )

        result = self.run_correction(generation)

        self.assertIsNone(result["execution"])

        execute.assert_not_called()

        generate.assert_not_called()

    @patch("app.services.sql_correction.generate_text")
    @patch("app.services.sql_correction.execute_sql")
    def test_correction_returns_unsupported(self, execute, generate):
        execute.side_effect = make_database_error("42703")

        generate.return_value = make_ai_response(
            sql="",
            status="unsupported",
        )

        result = self.run_correction()

        self.assertEqual(
            result["status"],
            "unsupported",
        )

        self.assertIsNone(result["execution"])

        self.assertFalse(result["correction"]["successful"])

        execute.assert_called_once()

        generate.assert_called_once()


if __name__ == "__main__":
    unittest.main()
