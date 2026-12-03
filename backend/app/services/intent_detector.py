from app.services.entity_linker import normalized_tokens


def contains_phrase(
    tokens: tuple[str, ...],
    phrases: tuple[str, ...],
) -> bool:

    for phrase in phrases:
        target = normalized_tokens(phrase)

        if not target:
            continue

        length = len(target)

        for index in range(len(tokens) - length + 1):
            if tokens[index : index + length] == target:
                return True

    return False


def detect_intent(
    question: str,
    entities: list[dict] | None = None,
) -> dict:

    tokens = normalized_tokens(question)

    entities = entities or []

    entity_types = {entity["entity_type"] for entity in entities}

    def has(*phrases):
        return contains_phrase(tokens, phrases)

    customer = has(
        "customer",
        "customers",
        "grahak",
        "ग्राहक",
        "registered users",
    )

    order = has(
        "order",
        "orders",
        "ऑर्डर",
    )

    product = (
        has(
            "product",
            "products",
            "item",
            "items",
            "उत्पाद",
        )
        or "product" in entity_types
    )

    category = (
        has(
            "category",
            "categories",
            "श्रेणी",
        )
        or "category" in entity_types
    )

    payment = (
        has(
            "payment",
            "payments",
            "payment method",
            "paid",
            "भुगतान",
        )
        or "payment_method" in entity_types
    )

    revenue = has(
        "revenue",
        "sales",
        "bikri",
        "kamai",
        "बिक्री",
        "राजस्व",
        "turnover",
    )

    volume = has(
        "units",
        "quantity",
        "sales volume",
        "units sold",
        "मात्रा",
    ) or (product and has("sold", "bike", "bikne") and not revenue)

    average_order = has(
        "average order value",
        "aov",
        "average order amount",
    )

    count = has(
        "count",
        "how many",
        "number of",
        "kitne",
        "kitni",
        "कितने",
        "कितनी",
        "total",
        "registered",
    )

    uncertain = has(
        "profit",
        "margin",
        "gst",
        "tax",
        "shipping cost",
        "delivery address",
    )

    completed = has(
        "completed",
        "successful",
        "paid",
    )

    tables = set()

    intent = "unknown"

    if uncertain or customer and (revenue or volume or average_order):
        intent = "unknown"

    elif average_order:
        if product or category:
            intent = "unknown"
        else:
            intent = "average_order_value"
            tables.update(["orders", "payments"])

    elif volume:
        intent = "sales_volume"
        tables.update(
            [
                "orders",
                "payments",
                "order_items",
            ]
        )

        if product or category:
            tables.add("products")

    elif revenue:
        if product or category:
            intent = "product_revenue"

            tables.update(
                [
                    "orders",
                    "payments",
                    "order_items",
                    "products",
                ]
            )
        else:
            intent = "revenue"
            tables.update(["orders", "payments"])

    elif customer and count:
        intent = "customer_count"
        tables.add("customers")

        if order or payment or completed:
            tables.add("orders")

        if product or category:
            tables.update(
                [
                    "orders",
                    "order_items",
                    "products",
                ]
            )

    elif order and count:
        intent = "order_count"
        tables.add("orders")

        if product or category:
            tables.update(
                [
                    "order_items",
                    "products",
                ]
            )

    elif payment:
        intent = "payment_analysis"
        tables.add("payments")

        if order or completed:
            tables.add("orders")

    elif (product or category) and count:
        intent = "catalogue_analysis"
        tables.add("products")

    if intent != "unknown":
        if category:
            tables.add("categories")

        if payment:
            tables.add("payments")

        if has(
            "payment method",
            "payment methods",
            "payment type",
        ):
            tables.add("payment_methods")

        if has(
            "state",
            "states",
            "state wise",
            "राज्य",
        ):
            tables.add("states")

        if has(
            "city",
            "cities",
            "city wise",
            "शहर",
        ):
            tables.add("cities")

        if completed and intent in {
            "order_count",
            "customer_count",
        }:
            tables.add("payments")

    return {
        "intent": intent,
        "required_tables": sorted(f"retail.{table}" for table in tables),
        "requires_full_schema": intent == "unknown",
    }
