import json
import unittest
from datetime import date
from decimal import Decimal

from app.evaluation.generate_references import (
    DATASET_PATH,
    serialize_value,
    validate_reference_columns,
    validate_reference_coverage,
)
from app.evaluation.reference_queries import (
    REFERENCE_QUERIES,
)


class TestEvaluationReferences(unittest.TestCase):
    @classmethod
    def setUpClass(cls):

        dataset = json.loads(DATASET_PATH.read_text(encoding="utf-8"))

        cls.questions = dataset["questions"]

    def test_reference_count(self):

        self.assertEqual(
            len(REFERENCE_QUERIES),
            16,
        )

    def test_reference_coverage(self):

        validate_reference_coverage(self.questions)

    def test_behavioural_questions_have_no_sql(self):

        for question in self.questions:
            if question["expected_status"] != "success":
                self.assertNotIn(
                    question["id"],
                    REFERENCE_QUERIES,
                )

    def test_references_start_with_select(self):

        for question_id, sql in REFERENCE_QUERIES.items():
            with self.subTest(question=question_id):
                self.assertTrue(sql.strip().upper().startswith("SELECT"))

    def test_decimal_serialization(self):

        self.assertEqual(
            serialize_value(Decimal("123456.7800")),
            "123456.7800",
        )

    def test_date_serialization(self):

        self.assertEqual(
            serialize_value(date(2025, 4, 1)),
            "2025-04-01",
        )

    def test_reference_column_validation(self):

        question = {
            "id": "Q01",
            "expected_columns": ["returned_orders"],
        }

        validate_reference_columns(
            question,
            ["returned_orders"],
        )

        with self.assertRaises(ValueError):
            validate_reference_columns(
                question,
                ["incorrect_column"],
            )

    def test_missing_reference_detection(self):

        incomplete_questions = [
            question for question in self.questions if question["id"] != "Q01"
        ]

        with self.assertRaises(ValueError):
            validate_reference_coverage(incomplete_questions)


if __name__ == "__main__":
    unittest.main()
