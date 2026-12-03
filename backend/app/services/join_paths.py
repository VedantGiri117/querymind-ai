from collections import deque
from itertools import pairwise

from app.services.schema_graph import get_join_conditions


def bfs_parents(
    graph: dict,
    source: str,
) -> dict:

    if source not in graph["nodes"]:
        raise ValueError(f"Unknown table: {source}")

    queue = deque([source])

    parents = {
        source: None,
    }

    while queue:
        current = queue.popleft()

        for neighbor in graph["adjacency"][current]:
            if neighbor in parents:
                continue

            parents[neighbor] = current

            queue.append(neighbor)

    return parents


def reconstruct_path(
    parents: dict,
    destination: str,
) -> list[str]:

    if destination not in parents:
        return []

    path = []

    current = destination

    while current is not None:
        path.append(current)
        current = parents[current]

    path.reverse()

    return path


def shortest_join_path(
    graph: dict,
    source: str,
    destination: str,
) -> list[str]:

    if destination not in graph["nodes"]:
        raise ValueError(f"Unknown table: {destination}")

    parents = bfs_parents(graph, source)

    return reconstruct_path(
        parents,
        destination,
    )


def build_join_plan(
    graph: dict,
    required_tables: list[str],
    root: str | None = None,
) -> dict:

    required = set(required_tables)

    if not required:
        raise ValueError("At least one required table is needed.")

    unknown_tables = required - set(graph["nodes"])

    if unknown_tables:
        raise ValueError(f"Unknown tables: {sorted(unknown_tables)}")

    if root is None:
        root = min(required)

    if root not in required:
        raise ValueError("Root must be a required table.")

    parents = bfs_parents(graph, root)

    selected_tables = {root}

    paths = {}

    join_edges = {}

    for destination in sorted(required):
        path = reconstruct_path(
            parents,
            destination,
        )

        if not path:
            raise ValueError(f"No join path between {root} and {destination}")

        paths[destination] = path

        selected_tables.update(path)

        for left, right in pairwise(path):
            edge_key = (left, right)

            if edge_key in join_edges:
                continue

            options = get_join_conditions(
                graph,
                left,
                right,
            )

            if not options:
                raise ValueError(
                    f"Missing foreign-key relationship between {left} and {right}"
                )

            join_edges[edge_key] = {
                "left_table": left,
                "right_table": right,
                "join_options": options,
            }

    bridge_tables = selected_tables - required

    excluded_tables = set(graph["nodes"]) - selected_tables

    return {
        "root": root,
        "required_tables": sorted(required),
        "selected_tables": sorted(selected_tables),
        "bridge_tables": sorted(bridge_tables),
        "excluded_tables": sorted(excluded_tables),
        "paths": paths,
        "joins": list(join_edges.values()),
        "required_table_count": len(required),
        "selected_table_count": len(selected_tables),
        "bridge_table_count": len(bridge_tables),
        "join_count": len(join_edges),
        "total_table_count": graph["node_count"],
    }
