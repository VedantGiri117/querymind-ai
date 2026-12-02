
-- QueryMind AI
-- Indian Retail Intelligence
-- Synthetic relational dataset

BEGIN;

CREATE EXTENSION IF NOT EXISTS vector;
CREATE SCHEMA IF NOT EXISTS retail;

-- 1. States
CREATE TABLE retail.states (
    state_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    state_name VARCHAR(100) NOT NULL UNIQUE,
    state_code VARCHAR(10) NOT NULL UNIQUE
);

-- 2. Cities
CREATE TABLE retail.cities (
    city_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    state_id INTEGER NOT NULL
        REFERENCES retail.states(state_id),
    city_name VARCHAR(100) NOT NULL,
    UNIQUE (state_id, city_name)
);

-- 3. Customers
CREATE TABLE retail.customers (
    customer_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    city_id INTEGER NOT NULL
        REFERENCES retail.cities(city_id),
    customer_name VARCHAR(150) NOT NULL,
    signup_date DATE NOT NULL
);

-- 4. Categories
CREATE TABLE retail.categories (
    category_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT
);

-- 5. Products
CREATE TABLE retail.products (
    product_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    category_id INTEGER NOT NULL
        REFERENCES retail.categories(category_id),
    product_name VARCHAR(150) NOT NULL,
    price NUMERIC(12, 2) NOT NULL CHECK (price > 0)
);

-- 6. Payment methods
CREATE TABLE retail.payment_methods (
    method_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    method_name VARCHAR(50) NOT NULL UNIQUE
);

-- 7. Orders
CREATE TABLE retail.orders (
    order_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id INTEGER NOT NULL
        REFERENCES retail.customers(customer_id),
    order_date DATE NOT NULL,
    order_status VARCHAR(20) NOT NULL CHECK (
        order_status IN (
            'completed', 'pending',
            'cancelled', 'returned'
        )
    )
);

-- 8. Order items
CREATE TABLE retail.order_items (
    item_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id INTEGER NOT NULL
        REFERENCES retail.orders(order_id),
    product_id INTEGER NOT NULL
        REFERENCES retail.products(product_id),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price NUMERIC(12, 2) NOT NULL CHECK (unit_price > 0),
    discount_pct NUMERIC(5, 2) NOT NULL DEFAULT 0
        CHECK (discount_pct BETWEEN 0 AND 100)
);

-- 9. Payments
CREATE TABLE retail.payments (
    payment_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id INTEGER NOT NULL UNIQUE
        REFERENCES retail.orders(order_id),
    method_id INTEGER NOT NULL
        REFERENCES retail.payment_methods(method_id),
    amount NUMERIC(14, 2) NOT NULL CHECK (amount >= 0),
    payment_status VARCHAR(20) NOT NULL CHECK (
        payment_status IN (
            'paid', 'pending', 'failed', 'refunded'
        )
    )
);

COMMIT;
