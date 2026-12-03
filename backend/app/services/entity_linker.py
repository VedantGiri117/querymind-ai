import unicodedata
from collections import defaultdict
from time import perf_counter

from app.services.entity_aliases import ENTITY_ALIASES
from app.services.entity_lookup import (
    get_entity_catalog,
    lookup_exact,
)

ENTITY_COLUMNS = {
    "state": {
        "table": "retail.states",
        "column": "state_id",
    },
    "city": {
        "table": "retail.cities",
        "column": "city_id",
    },
    "category": {
        "table": "retail.categories",
        "column": "category_id",
    },
    "product": {
        "table": "retail.products",
        "column": "product_id",
    },
    "payment_method": {
        "table": "retail.payment_methods",
        "column": "method_id",
    },
}


def tokenize(value: str) -> list[str]:
    value = unicodedata.normalize("NFKC", value)

    tokens = []
    current = []

    for character in value:
        is_word_character = character.isalnum() or unicodedata.category(
            character
        ).startswith("M")

        if is_word_character:
            current.append(character)

        elif current:
            tokens.append("".join(current))
            current = []

    if current:
        tokens.append("".join(current))

    return tokens


def normalized_tokens(value: str) -> tuple[str, ...]:
    return tuple(token.casefold() for token in tokenize(value))


def build_alias_index(catalog: list[dict]) -> dict:
    index = defaultdict(list)

    def add_alias(
        alias: str,
        entity: dict,
        match_type: str,
    ) -> None:
        key = normalized_tokens(alias)

        if key:
            index[key].append(
                {
                    "entity": entity,
                    "match_type": match_type,
                }
            )

    for entity in catalog:
        add_alias(
            entity["name"],
            entity,
            "canonical",
        )

        if entity.get("code"):
            add_alias(
                entity["code"],
                entity,
                "code",
            )

    for entity_type, canonical_names in ENTITY_ALIASES.items():
        for canonical_name, aliases in canonical_names.items():
            matches = lookup_exact(
                canonical_name,
                catalog,
                entity_type=entity_type,
            )

            for entity in matches:
                for alias in aliases:
                    add_alias(
                        alias,
                        entity,
                        "alias",
                    )

    return dict(index)


def allow_state_code(
    tokens: list[str],
    position: int,
) -> bool:
    token = tokens[position]

    previous = tokens[position - 1].casefold() if position > 0 else ""

    following = tokens[position + 1].casefold() if position + 1 < len(tokens) else ""

    # Avoid interpreting "up to" as Uttar Pradesh.
    if token.casefold() == "up" and following == "to":
        return False

    if token.isupper():
        return True

    return previous in {
        "in",
        "from",
        "across",
    } or following in {
        "mein",
        "me",
        "se",
        "ka",
        "ki",
        "ke",
        "में",
        "से",
        "का",
        "की",
        "के",
    }


def format_link(
    entity: dict,
    mention: str,
    match_type: str,
) -> dict:
    location = ENTITY_COLUMNS[entity["entity_type"]]

    return {
        "mention": mention,
        "entity_type": entity["entity_type"],
        "entity_id": entity["entity_id"],
        "canonical_name": entity["name"],
        "code": entity.get("code"),
        "parent_id": entity.get("parent_id"),
        "parent_name": entity.get("parent_name"),
        "table": location["table"],
        "column": location["column"],
        "match_type": match_type,
    }


def link_entities(
    question: str,
    catalog: list[dict] | None = None,
) -> dict:
    question = question.strip()

    if not question:
        raise ValueError("Question cannot be empty.")

    if len(question) > 1000:
        raise ValueError("Question exceeds 1000 characters.")

    start_time = perf_counter()

    if catalog is None:
        catalog = get_entity_catalog()

    alias_index = build_alias_index(catalog)

    original_tokens = tokenize(question)

    tokens = [token.casefold() for token in original_tokens]

    max_alias_length = max(
        (len(key) for key in alias_index),
        default=0,
    )

    linked = {}
    ambiguous = []

    position = 0

    while position < len(tokens):
        matched = False

        maximum = min(
            max_alias_length,
            len(tokens) - position,
        )

        for length in range(maximum, 0, -1):
            phrase = tuple(tokens[position : position + length])

            candidates = alias_index.get(phrase, [])

            unique_candidates = {}

            for candidate in candidates:
                entity = candidate["entity"]

                if (
                    candidate["match_type"] == "code"
                    and entity["entity_type"] == "state"
                    and length == 1
                    and not allow_state_code(
                        original_tokens,
                        position,
                    )
                ):
                    continue

                identity = (
                    entity["entity_type"],
                    entity["entity_id"],
                )

                unique_candidates.setdefault(
                    identity,
                    candidate,
                )

            if not unique_candidates:
                continue

            mention = " ".join(original_tokens[position : position + length])

            matches = [
                format_link(
                    candidate["entity"],
                    mention,
                    candidate["match_type"],
                )
                for candidate in (unique_candidates.values())
            ]

            if len(matches) == 1:
                entity = matches[0]

                identity = (
                    entity["entity_type"],
                    entity["entity_id"],
                )

                linked.setdefault(
                    identity,
                    entity,
                )

            else:
                ambiguous.append(
                    {
                        "mention": mention,
                        "candidates": matches,
                    }
                )

            position += length
            matched = True
            break

        if not matched:
            position += 1

    entities = list(linked.values())

    return {
        "question": question,
        "entities": entities,
        "entity_count": len(entities),
        "ambiguous_entities": ambiguous,
        "requires_disambiguation": bool(ambiguous),
        "linked_tables": sorted({entity["table"] for entity in entities}),
        "catalog_size": len(catalog),
        "elapsed_seconds": round(
            perf_counter() - start_time,
            6,
        ),
    }
