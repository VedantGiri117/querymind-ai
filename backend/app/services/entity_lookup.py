import unicodedata
from collections import Counter

from sqlalchemy import text

from app.core.cache import ttl_cache
from app.db.readonly import readonly_engine

ENTITY_TYPES = {
    "state",
    "city",
    "category",
    "product",
    "payment_method",
}


ENTITY_CATALOG_SQL = text("""
    SELECT
        'state' AS entity_type,
        state_id AS entity_id,
        state_name AS name,
        state_code AS code,
        CAST(NULL AS bigint) AS parent_id,
        CAST(NULL AS text) AS parent_name
    FROM retail.states

    UNION ALL

    SELECT
        'city' AS entity_type,
        ci.city_id AS entity_id,
        ci.city_name AS name,
        NULL AS code,
        s.state_id AS parent_id,
        s.state_name AS parent_name
    FROM retail.cities ci
    JOIN retail.states s
        ON ci.state_id = s.state_id

    UNION ALL

    SELECT
        'category' AS entity_type,
        category_id AS entity_id,
        category_name AS name,
        NULL AS code,
        NULL AS parent_id,
        NULL AS parent_name
    FROM retail.categories

    UNION ALL

    SELECT
        'product' AS entity_type,
        pr.product_id AS entity_id,
        pr.product_name AS name,
        NULL AS code,
        ca.category_id AS parent_id,
        ca.category_name AS parent_name
    FROM retail.products pr
    JOIN retail.categories ca
        ON pr.category_id = ca.category_id

    UNION ALL

    SELECT
        'payment_method' AS entity_type,
        method_id AS entity_id,
        method_name AS name,
        NULL AS code,
        NULL AS parent_id,
        NULL AS parent_name
    FROM retail.payment_methods

    ORDER BY entity_type, name, entity_id
""")


def normalize_entity_text(value: str) -> str:
    normalized = unicodedata.normalize("NFKC", value)

    return " ".join(normalized.casefold().split())


@ttl_cache(ttl_seconds=60, maxsize=8)
def get_entity_catalog() -> list[dict]:
    with readonly_engine.connect() as conn:
        conn.exec_driver_sql("SET TRANSACTION READ ONLY")

        conn.exec_driver_sql("SET LOCAL statement_timeout = '5s'")

        result = conn.execute(ENTITY_CATALOG_SQL)

        return [dict(row) for row in result.mappings()]


def lookup_exact(
    value: str,
    catalog: list[dict],
    entity_type: str | None = None,
) -> list[dict]:

    normalized_value = normalize_entity_text(value)

    if not normalized_value:
        raise ValueError("Entity value cannot be empty.")

    if entity_type is not None and entity_type not in ENTITY_TYPES:
        raise ValueError("Unsupported entity type.")

    matches = []

    for entity in catalog:
        if entity_type is not None and entity["entity_type"] != entity_type:
            continue

        candidates = [
            entity["name"],
            entity.get("code"),
        ]

        normalized_candidates = {
            normalize_entity_text(candidate) for candidate in candidates if candidate
        }

        if normalized_value in normalized_candidates:
            matches.append(entity)

    return matches


def summarize_catalog(
    catalog: list[dict],
) -> dict:

    counts = Counter(entity["entity_type"] for entity in catalog)

    return {
        "total_entities": len(catalog),
        "entity_types": dict(sorted(counts.items())),
    }
