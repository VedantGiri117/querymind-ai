import unittest

from app.services.intent_detector import detect_intent
from app.services.schema_linker import (
    analyze_retrieval_evidence,
    filter_schema,
)


class TestSchemaLinker(unittest.TestCase):
    def test_customer_count(self):
        result = detect_intent("How many customers are registered?")

        self.assertEqual(
            result["intent"],
            "customer_count",
        )

        self.assertEqual(
            result["required_tables"],
            ["retail.customers"],
        )

    def test_order_count(self):
        result = detect_intent("How many orders have been placed?")

        self.assertEqual(
            result["required_tables"],
            ["retail.orders"],
        )

    def test_revenue(self):
        result = detect_intent("What is the total revenue?")

        self.assertEqual(
            set(result["required_tables"]),
            {"retail.orders", "retail.payments"},
        )

    def test_product_revenue(self):
        result = detect_intent("Which product generated the highest revenue?")

        self.assertEqual(
            result["intent"],
            "product_revenue",
        )

        self.assertIn(
            "retail.order_items",
            result["required_tables"],
        )

    def test_category_volume(self):
        result = detect_intent("Which category sold the most units?")

        self.assertEqual(
            result["intent"],
            "sales_volume",
        )

        self.assertIn(
            "retail.categories",
            result["required_tables"],
        )

    def test_hinglish_revenue(self):
        result = detect_intent("UP mein kul bikri kitni hui?")

        self.assertEqual(
            result["intent"],
            "revenue",
        )

    def test_entity_based_product_revenue(self):
        result = detect_intent(
            "Furniture ki total sales",
            entities=[{"entity_type": "category"}],
        )

        self.assertEqual(
            result["intent"],
            "product_revenue",
        )

        self.assertIn(
            "retail.categories",
            result["required_tables"],
        )

    def test_uncertain_intent(self):
        result = detect_intent("What is our total profit?")

        self.assertTrue(result["requires_full_schema"])

    def test_filter_schema(self):
        schema = {
            "schema": "retail",
            "tables": [
                {
                    "name": "customers",
                    "foreign_keys": [
                        {
                            "referenced_schema": "retail",
                            "referenced_table": "cities",
                        }
                    ],
                },
                {
                    "name": "cities",
                    "foreign_keys": [],
                },
            ],
        }

        filtered = filter_schema(
            schema,
            ["retail.customers"],
        )

        self.assertEqual(
            len(filtered["tables"]),
            1,
        )

        self.assertEqual(
            filtered["tables"][0]["foreign_keys"],
            [],
        )

        self.assertEqual(
            len(schema["tables"]),
            2,
        )

    def test_retrieval_compatibility(self):
        context = {
            "knowledge": [],
            "examples": [
                {
                    "document_key": "example.customers",
                    "metadata": {
                        "tables": ["retail.customers"],
                    },
                },
                {
                    "document_key": "example.revenue",
                    "metadata": {
                        "tables": [
                            "retail.orders",
                            "retail.payments",
                        ],
                    },
                },
            ],
        }

        result = analyze_retrieval_evidence(
            context,
            ["retail.customers"],
        )

        self.assertEqual(
            result["compatible_examples"],
            ["example.customers"],
        )


if __name__ == "__main__":
    unittest.main()
