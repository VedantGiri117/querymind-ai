import unittest

from app.services.entity_linker import link_entities


def make_entity(
    entity_type,
    entity_id,
    name,
    code=None,
):
    return {
        "entity_type": entity_type,
        "entity_id": entity_id,
        "name": name,
        "code": code,
        "parent_id": None,
        "parent_name": None,
    }


class TestEntityLinker(unittest.TestCase):
    def setUp(self):
        self.catalog = [
            make_entity("state", 2, "Uttar Pradesh", "UP"),
            make_entity("payment_method", 1, "UPI"),
            make_entity("payment_method", 2, "Cash on Delivery"),
            make_entity("category", 9, "Furniture"),
            make_entity("city", 7, "Bengaluru"),
            make_entity("product", 169, "Basic Bookshelf"),
            make_entity("product", 170, "Bookshelf"),
        ]

    def resolve(self, question):
        return link_entities(
            question,
            catalog=self.catalog,
        )

    def test_multiple_entities(self):
        result = self.resolve("UP mein UPI se Furniture ki sales")

        self.assertEqual(result["entity_count"], 3)

    def test_upi_does_not_match_up(self):
        result = self.resolve("Show UPI payments")

        self.assertEqual(result["entity_count"], 1)

        self.assertEqual(
            result["entities"][0]["entity_type"],
            "payment_method",
        )

    def test_cod_alias(self):
        result = self.resolve("Show COD orders")

        self.assertEqual(
            result["entities"][0]["canonical_name"],
            "Cash on Delivery",
        )

    def test_city_alias(self):
        result = self.resolve("Sales in Bangalore")

        self.assertEqual(
            result["entities"][0]["canonical_name"],
            "Bengaluru",
        )

    def test_hindi_entities(self):
        result = self.resolve("उत्तर प्रदेश में यूपीआई से फर्नीचर")

        self.assertEqual(result["entity_count"], 3)

    def test_longest_phrase(self):
        result = self.resolve("Basic Bookshelf sales")

        self.assertEqual(result["entity_count"], 1)

        self.assertEqual(
            result["entities"][0]["canonical_name"],
            "Basic Bookshelf",
        )

    def test_false_positive_up(self):
        result = self.resolve("Show sales up to November")

        self.assertEqual(result["entity_count"], 0)

    def test_lowercase_state_code(self):
        result = self.resolve("up mein revenue kitna hai?")

        self.assertEqual(result["entity_count"], 1)

    def test_duplicate_mentions(self):
        result = self.resolve("UPI orders and UPI payments")

        self.assertEqual(result["entity_count"], 1)

    def test_ambiguity(self):
        catalog = self.catalog + [
            make_entity("state", 1, "Delhi", "DL"),
            make_entity("city", 100, "Delhi"),
        ]

        result = link_entities(
            "Show sales in Delhi",
            catalog=catalog,
        )

        self.assertTrue(result["requires_disambiguation"])

        self.assertEqual(
            len(result["ambiguous_entities"][0]["candidates"]),
            2,
        )

    def test_unknown_entity(self):
        result = self.resolve("Unknown Entity XYZ")

        self.assertEqual(result["entity_count"], 0)

    def test_empty_question(self):
        with self.assertRaises(ValueError):
            self.resolve("   ")


if __name__ == "__main__":
    unittest.main()
