import unittest

from app.services.join_paths import (
    bfs_parents,
    build_join_plan,
    shortest_join_path,
)


def make_graph():
    adjacency = {
        "states": ["cities"],
        "cities": ["customers", "states"],
        "customers": ["cities", "orders"],
        "orders": ["customers", "payments"],
        "payments": ["orders"],
        "isolated": [],
    }

    edges = [
        ("cities", "states", "state_id"),
        ("customers", "cities", "city_id"),
        ("orders", "customers", "customer_id"),
        ("payments", "orders", "order_id"),
    ]

    return {
        "nodes": {table: {} for table in adjacency},
        "adjacency": adjacency,
        "edges": [
            {
                "source_table": source,
                "target_table": target,
                "source_columns": [column],
                "target_columns": [column],
            }
            for source, target, column in edges
        ],
        "node_count": len(adjacency),
        "edge_count": len(edges),
    }


class TestJoinPaths(unittest.TestCase):
    def setUp(self):
        self.graph = make_graph()

    def test_same_table(self):
        self.assertEqual(
            shortest_join_path(
                self.graph,
                "orders",
                "orders",
            ),
            ["orders"],
        )

    def test_direct_path(self):
        self.assertEqual(
            shortest_join_path(
                self.graph,
                "orders",
                "payments",
            ),
            ["orders", "payments"],
        )

    def test_multi_hop_path(self):
        self.assertEqual(
            shortest_join_path(
                self.graph,
                "states",
                "customers",
            ),
            ["states", "cities", "customers"],
        )

    def test_reverse_path(self):
        self.assertEqual(
            shortest_join_path(
                self.graph,
                "customers",
                "states",
            ),
            ["customers", "cities", "states"],
        )

    def test_disconnected_table(self):
        self.assertEqual(
            shortest_join_path(
                self.graph,
                "states",
                "isolated",
            ),
            [],
        )

        with self.assertRaises(ValueError):
            build_join_plan(
                self.graph,
                ["states", "isolated"],
            )

    def test_unknown_table(self):
        with self.assertRaises(ValueError):
            bfs_parents(
                self.graph,
                "unknown",
            )

    def test_empty_required_tables(self):
        with self.assertRaises(ValueError):
            build_join_plan(
                self.graph,
                [],
            )

    def test_bridge_table(self):
        plan = build_join_plan(
            self.graph,
            ["states", "customers"],
        )

        self.assertEqual(
            plan["bridge_tables"],
            ["cities"],
        )

        self.assertEqual(
            plan["selected_table_count"],
            3,
        )

    def test_shared_edges_not_duplicated(self):
        plan = build_join_plan(
            self.graph,
            ["states", "orders", "payments"],
            root="states",
        )

        self.assertEqual(
            plan["join_count"],
            4,
        )

        self.assertEqual(
            plan["selected_table_count"],
            5,
        )

    def test_invalid_root(self):
        with self.assertRaises(ValueError):
            build_join_plan(
                self.graph,
                ["states", "orders"],
                root="payments",
            )


if __name__ == "__main__":
    unittest.main()
