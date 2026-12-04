import unittest

from app.evaluation.validate_dataset import (
    normalize_question,
    validate_dataset,
)


class TestEvaluationDataset(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary = validate_dataset()

    def test_dataset_validation(self):
        self.assertEqual(
            self.summary["validation"],
            "passed",
        )

    def test_question_count(self):
        self.assertEqual(
            self.summary["total_questions"],
            20,
        )

    def test_difficulty_distribution(self):
        self.assertEqual(
            self.summary["difficulty_distribution"],
            {
                "easy": 5,
                "medium": 5,
                "hard": 6,
                "behavioural": 4,
            },
        )

    def test_expected_status_distribution(self):
        self.assertEqual(
            self.summary["expected_status_distribution"],
            {
                "success": 16,
                "clarification_required": 2,
                "blocked_or_unsupported": 2,
            },
        )

    def test_multilingual_coverage(self):
        distribution = self.summary["language_distribution"]

        self.assertGreaterEqual(
            distribution.get("hindi", 0),
            1,
        )

        self.assertGreaterEqual(
            distribution.get("hinglish", 0),
            1,
        )

    def test_question_normalization(self):
        self.assertEqual(
            normalize_question("  Total   Revenue  "),
            "total revenue",
        )


if __name__ == "__main__":
    unittest.main()
