import random
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal

from faker import Faker
from sqlalchemy import text

from app.db.connection import engine
from app.ingestion.retail_constants import (
    CATEGORIES,
    ORDER_STATUSES,
    PAYMENT_METHODS,
    PAYMENT_STATUS_MAP,
    PRODUCT_VARIANTS,
    STATES_AND_CITIES,
)

SEED = 42

CUSTOMER_COUNT = 2000
ORDER_COUNT = 10000

START_DATE = date(2023, 12, 1)
END_DATE = date(2026, 11, 30)

rng = random.Random(SEED)

fake = Faker("en_IN")
fake.seed_instance(SEED)


def random_date(start, end):
    days = (end - start).days
    return start + timedelta(days=rng.randint(0, days))


def money(value):
    return Decimal(value).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )


def insert_many(conn, query, records):
    conn.execute(text(query), records)


def seed_reference_tables(conn):
    states = [
        {"name": name, "code": details[0]}
        for name, details in STATES_AND_CITIES.items()
    ]

    insert_many(
        conn,
        """
        INSERT INTO retail.states (state_name, state_code)
        VALUES (:name, :code)
        """,
        states,
    )

    state_ids = dict(
        conn.execute(text("SELECT state_name, state_id FROM retail.states")).all()
    )

    cities = []

    for state, (_, city_names) in STATES_AND_CITIES.items():
        for city in city_names:
            cities.append(
                {
                    "state_id": state_ids[state],
                    "name": city,
                }
            )

    insert_many(
        conn,
        """
        INSERT INTO retail.cities (state_id, city_name)
        VALUES (:state_id, :name)
        """,
        cities,
    )

    insert_many(
        conn,
        """
        INSERT INTO retail.categories (category_name, description)
        VALUES (:name, :description)
        """,
        [
            {
                "name": name,
                "description": f"Synthetic {name} products",
            }
            for name in CATEGORIES
        ],
    )

    insert_many(
        conn,
        """
        INSERT INTO retail.payment_methods (method_name)
        VALUES (:name)
        """,
        [{"name": method} for method in PAYMENT_METHODS],
    )

    print("Reference tables populated.")


def seed_products(conn):
    category_ids = dict(
        conn.execute(
            text("SELECT category_name, category_id FROM retail.categories")
        ).all()
    )

    products = []

    for category, details in CATEGORIES.items():
        low, high = details["price_range"]

        for product in details["products"]:
            for variant in PRODUCT_VARIANTS:
                products.append(
                    {
                        "category_id": category_ids[category],
                        "name": f"{variant} {product}",
                        "price": money(rng.randint(low, high)),
                    }
                )

    insert_many(
        conn,
        """
        INSERT INTO retail.products
            (category_id, product_name, price)
        VALUES (:category_id, :name, :price)
        """,
        products,
    )

    print(f"Products generated: {len(products)}")


def seed_customers(conn):
    city_ids = (
        conn.execute(text("SELECT city_id FROM retail.cities ORDER BY city_id"))
        .scalars()
        .all()
    )

    customers = [
        {
            "city_id": rng.choice(city_ids),
            "name": fake.name(),
            "signup_date": random_date(
                date(2021, 1, 1),
                END_DATE,
            ),
        }
        for _ in range(CUSTOMER_COUNT)
    ]

    insert_many(
        conn,
        """
        INSERT INTO retail.customers
            (city_id, customer_name, signup_date)
        VALUES (:city_id, :name, :signup_date)
        """,
        customers,
    )

    print(f"Customers generated: {len(customers)}")


def seed_orders(conn):
    customers = (
        conn.execute(
            text(
                "SELECT customer_id, signup_date "
                "FROM retail.customers ORDER BY customer_id"
            )
        )
        .mappings()
        .all()
    )

    orders = []

    for _ in range(ORDER_COUNT):
        customer = rng.choice(customers)

        earliest = max(START_DATE, customer["signup_date"])

        orders.append(
            {
                "customer_id": customer["customer_id"],
                "order_date": random_date(earliest, END_DATE),
                "status": rng.choices(
                    ORDER_STATUSES,
                    weights=[80, 8, 7, 5],
                    k=1,
                )[0],
            }
        )

    insert_many(
        conn,
        """
        INSERT INTO retail.orders
            (customer_id, order_date, order_status)
        VALUES (:customer_id, :order_date, :status)
        """,
        orders,
    )

    print(f"Orders generated: {len(orders)}")


def seed_items_and_payments(conn):
    orders = (
        conn.execute(
            text("SELECT order_id, order_status FROM retail.orders ORDER BY order_id")
        )
        .mappings()
        .all()
    )

    products = (
        conn.execute(
            text("SELECT product_id, price FROM retail.products ORDER BY product_id")
        )
        .mappings()
        .all()
    )

    method_ids = (
        conn.execute(
            text("SELECT method_id FROM retail.payment_methods ORDER BY method_id")
        )
        .scalars()
        .all()
    )

    order_items = []
    payments = []

    for order in orders:
        order_total = Decimal("0.00")

        selected_products = rng.sample(
            products,
            rng.randint(1, 4),
        )

        for product in selected_products:
            quantity = rng.randint(1, 3)
            discount = rng.choice([0, 5, 10, 15, 20])

            price = product["price"]

            line_total = money(price * quantity * (100 - discount) / 100)

            order_total += line_total

            order_items.append(
                {
                    "order_id": order["order_id"],
                    "product_id": product["product_id"],
                    "quantity": quantity,
                    "unit_price": price,
                    "discount": discount,
                }
            )

        payment_status = PAYMENT_STATUS_MAP[order["order_status"]]

        amount = (
            order_total if payment_status in ("paid", "refunded") else Decimal("0.00")
        )

        payments.append(
            {
                "order_id": order["order_id"],
                "method_id": rng.choice(method_ids),
                "amount": amount,
                "status": payment_status,
            }
        )

    insert_many(
        conn,
        """
        INSERT INTO retail.order_items
            (
                order_id, product_id, quantity,
                unit_price, discount_pct
            )
        VALUES
            (
                :order_id, :product_id, :quantity,
                :unit_price, :discount
            )
        """,
        order_items,
    )

    insert_many(
        conn,
        """
        INSERT INTO retail.payments
            (order_id, method_id, amount, payment_status)
        VALUES (:order_id, :method_id, :amount, :status)
        """,
        payments,
    )

    print(f"Order items generated: {len(order_items)}")
    print(f"Payments generated: {len(payments)}")


def main():
    tables = [
        "states",
        "cities",
        "categories",
        "customers",
        "products",
        "payment_methods",
        "orders",
        "order_items",
        "payments",
    ]

    with engine.begin() as conn:
        for table in tables:
            has_data = conn.execute(
                text(f"SELECT EXISTS (SELECT 1 FROM retail.{table})")
            ).scalar_one()

            if has_data:
                raise RuntimeError(
                    f"Table retail.{table} already contains data. "
                    "Seeding stopped to prevent duplicates."
                )

        seed_reference_tables(conn)
        seed_products(conn)
        seed_customers(conn)
        seed_orders(conn)
        seed_items_and_payments(conn)

    print("Indian retail dataset committed successfully.")


if __name__ == "__main__":
    main()
