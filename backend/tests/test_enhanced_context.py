import unittest

from app.prompts.enhanced_text_to_sql import (
    build_enhanced_system_prompt,
    compact_json,
    filter_retrieved_context,
)
from app.prompts.text_to_sql import build_system_prompt


def make_document(
    key,
    tables,
    verified=True,
):
    return {
        "document_key": key,
        "content": "Example database knowledge.",
        "metadata": {
            "tables": tables,
            "verified": verified,
            "question": "How many customers?",
            "sql": "SELECT COUNT(*) FROM retail.customers",
        },
    }


class TestEnhancedContext(unittest.TestCase):
    def setUp(self):

        self.selected = [
            "retail.customers",
            "retail.cities",
            "retail.states",
        ]

        self.context = {
            "knowledge": [
                make_document(
                    "table.customers",
                    ["retail.customers"],
                ),
                make_document(
                    "rule.revenue",
                    ["retail.orders", "retail.payments"],
                ),
            ],
            "examples": [
                make_document(
                    "example.customer_count",
                    ["retail.customers"],
                ),
                make_document(
                    "example.revenue",
                    ["retail.orders", "retail.payments"],
                ),
            ],
        }

        self.schema_result = {
            "intent": "customer_count",
            "schema_context": ("TABLE retail.customers"),
            "entities": [
                {
                    "mention": "UP",
                    "entity_type": "state",
                    "canonical_name": "Uttar Pradesh",
                    "table": "retail.states",
                    "column": "state_id",
                    "entity_id": 2,
                }
            ],
            "ambiguous_entities": [],
            "join_plan": {
                "selected_tables": self.selected,
                "joins": [
                    {
                        "left_table": "retail.customers",
                        "right_table": "retail.cities",
                        "join_options": [
                            ["retail.customers.city_id = retail.cities.city_id"]
                        ],
                    }
                ],
            },
        }

    def test_filter_knowledge(self):
        result = filter_retrieved_context(
            self.context,
            self.selected,
        )

        self.assertEqual(result["knowledge_count"], 1)

        self.assertEqual(
            result["knowledge"][0]["document_key"],
            "table.customers",
        )

    def test_filter_examples(self):
        result = filter_retrieved_context(
            self.context,
            self.selected,
        )

        self.assertEqual(result["examples_count"], 1)

    def test_unverified_example_excluded(self):

        context = {
            "knowledge": [],
            "examples": [
                make_document(
                    "example.unverified",
                    ["retail.customers"],
                    verified=False,
                )
            ],
        }

        result = filter_retrieved_context(
            context,
            self.selected,
        )

        self.assertEqual(result["examples_count"], 0)

    def test_entity_context(self):

        prompt = build_enhanced_system_prompt(
            self.schema_result,
            self.context,
        )

        self.assertIn("Uttar Pradesh", prompt)
        self.assertIn('"id":2', prompt)
        self.assertIn("state_id", prompt)

    def test_join_conditions(self):

        prompt = build_enhanced_system_prompt(
            self.schema_result,
            self.context,
        )

        self.assertIn(
            "retail.customers.city_id = retail.cities.city_id",
            prompt,
        )

    def test_original_system_prompt_preserved(self):

        original = build_system_prompt(self.schema_result["schema_context"])

        enhanced = build_enhanced_system_prompt(
            self.schema_result,
            self.context,
        )

        self.assertTrue(enhanced.startswith(original))

    def test_empty_retrieval_context(self):

        result = filter_retrieved_context(
            {},
            self.selected,
        )

        self.assertEqual(result["knowledge_count"], 0)

        self.assertEqual(result["examples_count"], 0)

    def test_compact_json(self):

        result = compact_json(
            {
                "name": "Uttar Pradesh",
                "id": 2,
            }
        )

        self.assertEqual(
            result,
            '{"name":"Uttar Pradesh","id":2}',
        )


if __name__ == "__main__":
    unittest.main()
