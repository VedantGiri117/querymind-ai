import unittest

from app.services.schema_graph import (
    build_schema_graph,
    get_join_conditions,
    get_neighbors,
    summarize_graph,
)


class TestSchemaGraph(unittest.TestCase):
    def setUp(self):
        self.schema = {
            "schema": "retail",
            "tables": [
                {
                    "name": "states",
                    "foreign_keys": [],
                },
                {
                    "name": "cities",
                    "foreign_keys": [
                        {
                            "columns": ["state_id"],
                            "referenced_schema": "retail",
                            "referenced_table": "states",
                            "referenced_columns": ["state_id"],
                        }
                    ],
                },
                {
                    "name": "customers",
                    "foreign_keys": [
                        {
                            "columns": ["city_id"],
                            "referenced_schema": "retail",
                            "referenced_table": "cities",
                            "referenced_columns": ["city_id"],
                        }
                    ],
                },
            ],
        }

        self.graph = build_schema_graph(self.schema)

    def test_node_count(self):
        self.assertEqual(self.graph["node_count"], 3)

    def test_edge_count(self):
        self.assertEqual(self.graph["edge_count"], 2)

    def test_bidirectional_adjacency(self):
        self.assertIn(
            "retail.states",
            get_neighbors(
                self.graph,
                "retail.cities",
            ),
        )

        self.assertIn(
            "retail.cities",
            get_neighbors(
                self.graph,
                "retail.states",
            ),
        )

    def test_forward_join(self):
        result = get_join_conditions(
            self.graph,
            "retail.cities",
            "retail.states",
        )

        self.assertEqual(
            result,
            [["retail.cities.state_id = retail.states.state_id"]],
        )

    def test_reverse_join(self):
        result = get_join_conditions(
            self.graph,
            "retail.states",
            "retail.cities",
        )

        self.assertEqual(
            result,
            [["retail.states.state_id = retail.cities.state_id"]],
        )

    def test_no_direct_join(self):
        result = get_join_conditions(
            self.graph,
            "retail.states",
            "retail.customers",
        )

        self.assertEqual(result, [])

    def test_unknown_table(self):
        with self.assertRaises(ValueError):
            get_neighbors(
                self.graph,
                "retail.unknown",
            )

    def test_degree_sum(self):
        summary = summarize_graph(self.graph)

        self.assertEqual(summary["degree_sum"], 4)

    def test_unknown_foreign_key_target(self):
        self.schema["tables"][1]["foreign_keys"][0]["referenced_table"] = "unknown"

        with self.assertRaises(ValueError):
            build_schema_graph(self.schema)

    def test_composite_foreign_key(self):
        foreign_key = self.schema["tables"][1]["foreign_keys"][0]

        foreign_key["columns"] = [
            "state_id",
            "region_id",
        ]

        foreign_key["referenced_columns"] = [
            "state_id",
            "region_id",
        ]

        graph = build_schema_graph(self.schema)

        result = get_join_conditions(
            graph,
            "retail.cities",
            "retail.states",
        )

        self.assertEqual(len(result), 1)
        self.assertEqual(len(result[0]), 2)


if __name__ == "__main__":
    unittest.main()
