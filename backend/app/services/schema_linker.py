from time import perf_counter

from app.services.entity_linker import link_entities
from app.services.intent_detector import detect_intent
from app.services.join_paths import build_join_plan
from app.services.schema import (
    extract_schema,
    format_schema_for_llm,
)
from app.services.schema_graph import build_schema_graph


def filter_schema(
    schema: dict,
    selected_tables: list[str],
) -> dict:

    selected = set(selected_tables)

    schema_name = schema["schema"]

    filtered_tables = []

    for table in schema["tables"]:
        full_name = f"{schema_name}.{table['name']}"

        if full_name not in selected:
            continue

        filtered_foreign_keys = []

        for foreign_key in table["foreign_keys"]:
            target_schema = foreign_key.get("referenced_schema") or schema_name

            target = f"{target_schema}.{foreign_key['referenced_table']}"

            if target in selected:
                filtered_foreign_keys.append(foreign_key)

        filtered_tables.append(
            {
                **table,
                "foreign_keys": filtered_foreign_keys,
            }
        )

    return {
        **schema,
        "tables": filtered_tables,
    }


def analyze_retrieval_evidence(
    retrieved_context: dict | None,
    selected_tables: list[str],
) -> dict:

    selected = set(selected_tables)

    context = retrieved_context or {}

    referenced_tables = set()

    compatible_knowledge = []
    compatible_examples = []

    for group, compatible in [
        ("knowledge", compatible_knowledge),
        ("examples", compatible_examples),
    ]:
        for document in context.get(group, []):
            tables = set(document.get("metadata", {}).get("tables", []))

            referenced_tables.update(tables)

            if tables and tables <= selected:
                compatible.append(document["document_key"])

    return {
        "retrieved_table_references": sorted(referenced_tables),
        "references_outside_selected_schema": sorted(referenced_tables - selected),
        "compatible_knowledge": compatible_knowledge,
        "compatible_examples": compatible_examples,
    }


def select_schema(
    question: str,
    schema: dict | None = None,
    entity_result: dict | None = None,
    retrieved_context: dict | None = None,
) -> dict:

    question = question.strip()

    if not question:
        raise ValueError("Question cannot be empty.")

    if len(question) > 1000:
        raise ValueError("Question exceeds 1000 characters.")

    start_time = perf_counter()

    if schema is None:
        schema = extract_schema()

    if entity_result is None:
        entity_result = link_entities(question)

    graph = build_schema_graph(schema)

    intent_result = detect_intent(
        question,
        entity_result["entities"],
    )

    required_tables = set(intent_result["required_tables"])

    required_tables.update(entity_result["linked_tables"])

    full_schema = (
        intent_result["requires_full_schema"]
        or entity_result.get("requires_disambiguation", False)
        or not required_tables
    )

    fallback_reason = None

    if full_schema:
        required_tables = set(graph["nodes"])

        if entity_result.get("requires_disambiguation", False):
            fallback_reason = "ambiguous_entities"

        elif intent_result["requires_full_schema"]:
            fallback_reason = "uncertain_intent"

        else:
            fallback_reason = "no_required_tables"

    root = (
        "retail.orders" if "retail.orders" in required_tables else min(required_tables)
    )

    plan = build_join_plan(
        graph,
        required_tables=sorted(required_tables),
        root=root,
    )

    selected_schema = filter_schema(
        schema,
        plan["selected_tables"],
    )

    original_columns = sum(len(table["columns"]) for table in schema["tables"])

    selected_columns = sum(len(table["columns"]) for table in selected_schema["tables"])

    original_count = len(schema["tables"])

    selected_count = len(selected_schema["tables"])

    reduction = (1 - selected_count / original_count) * 100

    evidence = analyze_retrieval_evidence(
        retrieved_context,
        plan["selected_tables"],
    )

    return {
        "question": question,
        "intent": intent_result["intent"],
        "entities": entity_result["entities"],
        "ambiguous_entities": entity_result.get("ambiguous_entities", []),
        "requires_disambiguation": entity_result.get("requires_disambiguation", False),
        "used_full_schema_fallback": full_schema,
        "fallback_reason": fallback_reason,
        "join_plan": plan,
        "selected_schema": selected_schema,
        "schema_context": format_schema_for_llm(selected_schema),
        "retrieval_evidence": evidence,
        "original_table_count": original_count,
        "selected_table_count": selected_count,
        "original_column_count": original_columns,
        "selected_column_count": selected_columns,
        "table_reduction_pct": round(reduction, 2),
        "elapsed_seconds": round(
            perf_counter() - start_time,
            6,
        ),
    }
