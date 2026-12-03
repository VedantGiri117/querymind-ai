from app.services.schema import extract_schema


def build_schema_graph(
    schema: dict,
) -> dict:

    schema_name = schema["schema"]

    nodes = {f"{schema_name}.{table['name']}": table for table in schema["tables"]}

    adjacency = {table_name: set() for table_name in nodes}

    edges = []

    for source_table, table in nodes.items():
        for foreign_key in table["foreign_keys"]:
            target_schema = foreign_key.get("referenced_schema") or schema_name

            target_table = f"{target_schema}.{foreign_key['referenced_table']}"

            if target_table not in nodes:
                raise ValueError(f"Unknown foreign-key target: {target_table}")

            source_columns = foreign_key["columns"]

            target_columns = foreign_key["referenced_columns"]

            if not source_columns or len(source_columns) != len(target_columns):
                raise ValueError("Invalid foreign-key relationship.")

            edge = {
                "source_table": source_table,
                "target_table": target_table,
                "source_columns": source_columns,
                "target_columns": target_columns,
            }

            edges.append(edge)

            adjacency[source_table].add(target_table)

            adjacency[target_table].add(source_table)

    return {
        "nodes": nodes,
        "edges": edges,
        "adjacency": {
            table: sorted(neighbors) for table, neighbors in adjacency.items()
        },
        "node_count": len(nodes),
        "edge_count": len(edges),
    }


def load_schema_graph() -> dict:
    schema = extract_schema()

    return build_schema_graph(schema)


def get_neighbors(
    graph: dict,
    table_name: str,
) -> list[str]:

    if table_name not in graph["nodes"]:
        raise ValueError(f"Unknown table: {table_name}")

    return graph["adjacency"][table_name]


def get_join_conditions(
    graph: dict,
    left_table: str,
    right_table: str,
) -> list[list[str]]:

    for table in (left_table, right_table):
        if table not in graph["nodes"]:
            raise ValueError(f"Unknown table: {table}")

    join_options = []

    for edge in graph["edges"]:
        source = edge["source_table"]
        target = edge["target_table"]

        if source == left_table and target == right_table:
            conditions = [
                f"{left_table}.{source_column} = {right_table}.{target_column}"
                for source_column, target_column in zip(
                    edge["source_columns"],
                    edge["target_columns"],
                )
            ]

            join_options.append(conditions)

        elif source == right_table and target == left_table:
            conditions = [
                f"{left_table}.{target_column} = {right_table}.{source_column}"
                for source_column, target_column in zip(
                    edge["source_columns"],
                    edge["target_columns"],
                )
            ]

            join_options.append(conditions)

    return join_options


def summarize_graph(graph: dict) -> dict:

    degrees = {
        table: len(neighbors) for table, neighbors in (graph["adjacency"].items())
    }

    return {
        "node_count": graph["node_count"],
        "edge_count": graph["edge_count"],
        "degree_sum": sum(degrees.values()),
        "table_degrees": dict(sorted(degrees.items())),
        "most_connected_tables": sorted(
            degrees,
            key=lambda table: (
                -degrees[table],
                table,
            ),
        ),
    }
