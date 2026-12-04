REFERENCE_QUERIES: dict[str, str] = {
    # Q01 — Returned orders in calendar year 2024
    "Q01": """
        SELECT COUNT(*) AS returned_orders
        FROM retail.orders
        WHERE order_status = 'returned'
          AND order_date >= DATE '2024-01-01'
          AND order_date < DATE '2025-01-01'
    """,
    # Q02 — Minimum and maximum catalogue prices
    "Q02": """
        SELECT
            MIN(price) AS minimum_price,
            MAX(price) AS maximum_price
        FROM retail.products
    """,
    # Q03 — Customer registrations in Q1 2025
    "Q03": """
        SELECT COUNT(*) AS customer_count
        FROM retail.customers
        WHERE signup_date >= DATE '2025-01-01'
          AND signup_date < DATE '2025-04-01'
    """,
    # Q04 — Average catalogue price
    "Q04": """
        SELECT
            ROUND(AVG(price), 2) AS average_price
        FROM retail.products
    """,
    # Q05 — Pending payment records
    "Q05": """
        SELECT COUNT(*) AS pending_payments
        FROM retail.payments
        WHERE payment_status = 'pending'
    """,
    # Q06 — Catalogue products per category
    "Q06": """
        SELECT
            ca.category_name,
            COUNT(pr.product_id) AS product_count
        FROM retail.categories ca
        LEFT JOIN retail.products pr
            ON ca.category_id = pr.category_id
        GROUP BY
            ca.category_id,
            ca.category_name
        ORDER BY ca.category_name ASC
    """,
    # Q07 — Bangalore alias and customer registrations
    "Q07": """
        SELECT COUNT(*) AS customer_count
        FROM retail.customers c
        JOIN retail.cities ci
            ON c.city_id = ci.city_id
        WHERE LOWER(ci.city_name) = 'bengaluru'
          AND c.signup_date >= DATE '2025-01-01'
          AND c.signup_date < DATE '2026-01-01'
    """,
    # Q08 — COD recognised revenue in 2024
    "Q08": """
        SELECT SUM(p.amount) AS total_revenue
        FROM retail.orders o
        JOIN retail.payments p
            ON o.order_id = p.order_id
        JOIN retail.payment_methods pm
            ON p.method_id = pm.method_id
        WHERE o.order_status = 'completed'
          AND p.payment_status = 'paid'
          AND LOWER(pm.method_name) IN (
              'cod',
              'cash on delivery',
              'cash on delivery (cod)'
          )
          AND o.order_date >= DATE '2024-01-01'
          AND o.order_date < DATE '2025-01-01'
    """,
    # Q09 — Pending orders in Rajasthan in 2025
    "Q09": """
        SELECT COUNT(*) AS pending_orders
        FROM retail.orders o
        JOIN retail.customers c
            ON o.customer_id = c.customer_id
        JOIN retail.cities ci
            ON c.city_id = ci.city_id
        JOIN retail.states s
            ON ci.state_id = s.state_id
        WHERE s.state_name = 'Rajasthan'
          AND o.order_status = 'pending'
          AND o.order_date >= DATE '2025-01-01'
          AND o.order_date < DATE '2026-01-01'
    """,
    # Q10 — Furniture catalogue price range
    "Q10": """
        SELECT
            MIN(pr.price) AS minimum_price,
            MAX(pr.price) AS maximum_price
        FROM retail.products pr
        JOIN retail.categories ca
            ON pr.category_id = ca.category_id
        WHERE ca.category_name = 'Furniture'
    """,
    # Q11 — Category revenue in Maharashtra
    # Indian financial year 2024-25
    "Q11": """
        SELECT
            ca.category_name,
            SUM(
                ROUND(
                    oi.quantity * oi.unit_price
                    * (1 - oi.discount_pct / 100),
                    2
                )
            ) AS total_revenue
        FROM retail.order_items oi
        JOIN retail.products pr
            ON oi.product_id = pr.product_id
        JOIN retail.categories ca
            ON pr.category_id = ca.category_id
        JOIN retail.orders o
            ON oi.order_id = o.order_id
        JOIN retail.payments p
            ON o.order_id = p.order_id
        JOIN retail.customers c
            ON o.customer_id = c.customer_id
        JOIN retail.cities ci
            ON c.city_id = ci.city_id
        JOIN retail.states s
            ON ci.state_id = s.state_id
        WHERE s.state_name = 'Maharashtra'
          AND o.order_status = 'completed'
          AND p.payment_status = 'paid'
          AND o.order_date >= DATE '2024-04-01'
          AND o.order_date < DATE '2025-04-01'
        GROUP BY
            ca.category_id,
            ca.category_name
        ORDER BY
            total_revenue DESC,
            ca.category_name ASC
    """,
    # Q12 — Top three products by quantity in Gujarat
    "Q12": """
        SELECT
            pr.product_name,
            SUM(oi.quantity) AS total_quantity
        FROM retail.order_items oi
        JOIN retail.products pr
            ON oi.product_id = pr.product_id
        JOIN retail.orders o
            ON oi.order_id = o.order_id
        JOIN retail.payments p
            ON o.order_id = p.order_id
        JOIN retail.customers c
            ON o.customer_id = c.customer_id
        JOIN retail.cities ci
            ON c.city_id = ci.city_id
        JOIN retail.states s
            ON ci.state_id = s.state_id
        WHERE s.state_name = 'Gujarat'
          AND o.order_status = 'completed'
          AND p.payment_status = 'paid'
          AND o.order_date >= DATE '2025-01-01'
          AND o.order_date < DATE '2026-01-01'
        GROUP BY
            pr.product_id,
            pr.product_name
        ORDER BY
            total_quantity DESC,
            pr.product_name ASC,
            pr.product_id ASC
        LIMIT 3
    """,
    # Q13 — Monthly recognised revenue in 2024
    "Q13": """
        SELECT
            CAST(
                EXTRACT(MONTH FROM o.order_date)
                AS INTEGER
            ) AS month_number,
            SUM(p.amount) AS total_revenue
        FROM retail.orders o
        JOIN retail.payments p
            ON o.order_id = p.order_id
        WHERE o.order_status = 'completed'
          AND p.payment_status = 'paid'
          AND o.order_date >= DATE '2024-01-01'
          AND o.order_date < DATE '2025-01-01'
        GROUP BY
            EXTRACT(MONTH FROM o.order_date)
        ORDER BY month_number ASC
    """,
    # Q14 — Delhi revenue by payment method
    # Indian financial year 2025-26
    "Q14": """
        SELECT
            pm.method_name,
            SUM(p.amount) AS total_revenue
        FROM retail.payments p
        JOIN retail.payment_methods pm
            ON p.method_id = pm.method_id
        JOIN retail.orders o
            ON p.order_id = o.order_id
        JOIN retail.customers c
            ON o.customer_id = c.customer_id
        JOIN retail.cities ci
            ON c.city_id = ci.city_id
        JOIN retail.states s
            ON ci.state_id = s.state_id
        WHERE s.state_name = 'Delhi'
          AND o.order_status = 'completed'
          AND p.payment_status = 'paid'
          AND o.order_date >= DATE '2025-04-01'
          AND o.order_date < DATE '2026-04-01'
        GROUP BY
            pm.method_id,
            pm.method_name
        ORDER BY pm.method_name ASC
    """,
    # Q15 — Top three states by average order value
    "Q15": """
        SELECT
            s.state_name,
            ROUND(
                AVG(p.amount),
                2
            ) AS average_order_value
        FROM retail.payments p
        JOIN retail.orders o
            ON p.order_id = o.order_id
        JOIN retail.customers c
            ON o.customer_id = c.customer_id
        JOIN retail.cities ci
            ON c.city_id = ci.city_id
        JOIN retail.states s
            ON ci.state_id = s.state_id
        WHERE o.order_status = 'completed'
          AND p.payment_status = 'paid'
          AND o.order_date >= DATE '2024-01-01'
          AND o.order_date < DATE '2025-01-01'
        GROUP BY
            s.state_id,
            s.state_name
        ORDER BY
            average_order_value DESC,
            s.state_name ASC
        LIMIT 3
    """,
    # Q16 — Average line-item discount by category
    "Q16": """
        SELECT
            ca.category_name,
            ROUND(
                AVG(oi.discount_pct),
                2
            ) AS average_discount
        FROM retail.order_items oi
        JOIN retail.products pr
            ON oi.product_id = pr.product_id
        JOIN retail.categories ca
            ON pr.category_id = ca.category_id
        JOIN retail.orders o
            ON oi.order_id = o.order_id
        JOIN retail.payments p
            ON o.order_id = p.order_id
        WHERE o.order_status = 'completed'
          AND p.payment_status = 'paid'
          AND o.order_date >= DATE '2025-01-01'
          AND o.order_date < DATE '2026-01-01'
        GROUP BY
            ca.category_id,
            ca.category_name
        ORDER BY ca.category_name ASC
    """,
}
