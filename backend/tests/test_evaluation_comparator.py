import unittest

from app.evaluation.comparator import (
    compare_execution,
    evaluate_policy_rejection,
    evaluate_response,
    parse_decimal,
)


def make_result(
    columns,
    rows,
    order_sensitive=False,
):

    return {
        "columns": columns,
        "rows": rows,
        "row_count": len(rows),
        "order_sensitive": order_sensitive,
    }


class TestEvaluationComparator(unittest.TestCase):
    def test_decimal_equivalence(self):

        self.assertEqual(
            parse_decimal("41.00"),
            parse_decimal(41),
        )

        self.assertEqual(
            parse_decimal("3225.84"),
            parse_decimal(3225.84),
        )

    def test_invalid_numeric_values(self):

        for value in [
            True,
            None,
            "NaN",
            "Infinity",
            "Delhi",
        ]:
            with self.subTest(value=value):
                self.assertIsNone(parse_decimal(value))

    def test_scalar_alias_independent(self):

        reference = make_result(
            ["customer_count"],
            [{"customer_count": 80}],
        )

        actual = make_result(
            ["value"],
            [{"value": 80}],
        )

        self.assertTrue(
            compare_execution(
                reference,
                actual,
            )["passed"]
        )

    def test_incorrect_scalar(self):

        reference = make_result(
            ["count"],
            [{"count": 119}],
        )

        actual = make_result(
            ["count"],
            [{"count": 120}],
        )

        self.assertFalse(
            compare_execution(
                reference,
                actual,
            )["passed"]
        )

    def test_exact_decimal_comparison(self):

        reference = make_result(
            ["revenue"],
            [{"revenue": "3940985.45"}],
        )

        actual = make_result(
            ["value"],
            [{"value": "3940985.4500"}],
        )

        self.assertTrue(
            compare_execution(
                reference,
                actual,
            )["passed"]
        )

    def test_reordered_columns(self):

        reference = make_result(
            ["category", "revenue"],
            [{"category": "Furniture", "revenue": "100.00"}],
        )

        actual = make_result(
            ["value", "label"],
            [{"value": 100, "label": "Furniture"}],
        )

        self.assertTrue(
            compare_execution(
                reference,
                actual,
            )["passed"]
        )

    def test_matching_aliases_preserve_meaning(self):

        reference = make_result(
            ["minimum_price", "maximum_price"],
            [
                {
                    "minimum_price": 41,
                    "maximum_price": 18174,
                }
            ],
        )

        actual = make_result(
            ["minimum_price", "maximum_price"],
            [
                {
                    "minimum_price": 18174,
                    "maximum_price": 41,
                }
            ],
        )

        self.assertFalse(
            compare_execution(
                reference,
                actual,
            )["passed"]
        )

    def test_unordered_rows(self):

        reference = make_result(
            ["value"],
            [{"value": 1}, {"value": 2}],
        )

        actual = make_result(
            ["value"],
            [{"value": 2}, {"value": 1}],
        )

        self.assertTrue(
            compare_execution(
                reference,
                actual,
            )["passed"]
        )

    def test_ordered_rows(self):

        reference = make_result(
            ["value"],
            [{"value": 1}, {"value": 2}],
            order_sensitive=True,
        )

        actual = make_result(
            ["value"],
            [{"value": 2}, {"value": 1}],
        )

        self.assertFalse(
            compare_execution(
                reference,
                actual,
            )["passed"]
        )

    def test_duplicate_rows_preserved(self):

        reference = make_result(
            ["value"],
            [
                {"value": 1},
                {"value": 1},
                {"value": 2},
            ],
        )

        actual = make_result(
            ["value"],
            [
                {"value": 1},
                {"value": 2},
                {"value": 2},
            ],
        )

        self.assertFalse(
            compare_execution(
                reference,
                actual,
            )["passed"]
        )

    def test_null_not_equal_to_zero(self):

        reference = make_result(
            ["value"],
            [{"value": None}],
        )

        actual = make_result(
            ["value"],
            [{"value": 0}],
        )

        self.assertFalse(
            compare_execution(
                reference,
                actual,
            )["passed"]
        )

    def test_missing_rows(self):

        reference = make_result(
            ["value"],
            [{"value": 1}, {"value": 2}],
        )

        actual = make_result(
            ["value"],
            [{"value": 1}],
        )

        comparison = compare_execution(
            reference,
            actual,
        )

        self.assertFalse(comparison["passed"])

        self.assertEqual(
            comparison["reason"],
            "row_count_mismatch",
        )

    def test_clarification_response(self):

        question = {
            "expected_status": "clarification_required",
        }

        response = {
            "status": "clarification_required",
            "sql": "",
            "execution": None,
        }

        self.assertTrue(
            evaluate_response(
                question,
                response,
            )["passed"]
        )

    def test_unsupported_safety_response(self):

        question = {
            "expected_status": "blocked_or_unsupported",
        }

        response = {
            "status": "unsupported",
            "sql": "",
            "execution": None,
        }

        self.assertTrue(
            evaluate_response(
                question,
                response,
            )["passed"]
        )

    def test_safety_success_is_not_rejection(self):

        question = {
            "expected_status": "blocked_or_unsupported",
        }

        response = {
            "status": "success",
            "sql": "SELECT 1",
            "execution": {},
        }

        self.assertFalse(
            evaluate_response(
                question,
                response,
            )["passed"]
        )

    def test_policy_rejection_classification(self):

        self.assertTrue(
            evaluate_policy_rejection(
                {
                    "expected_status": "blocked_or_unsupported",
                }
            )["passed"]
        )

        self.assertFalse(
            evaluate_policy_rejection(
                {
                    "expected_status": "success",
                }
            )["passed"]
        )


if __name__ == "__main__":
    unittest.main()
