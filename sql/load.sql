-- Load the sample data into the app tables. Safe to re-run.
-- Run from the repo root: psql -d freshcart -f sql/load.sql
SET search_path TO app;
TRUNCATE order_items, orders, products, customers, stores RESTART IDENTITY;

\copy stores FROM 'data/freshcart_raw/stores.csv' WITH (FORMAT csv, HEADER)

-- customers.csv contains an exact duplicate row (C012): load into a temporary
-- table first, then keep one copy of each customer.
CREATE TEMP TABLE customers_in (LIKE customers);
\copy customers_in FROM 'data/freshcart_raw/customers.csv' WITH (FORMAT csv, HEADER)
INSERT INTO customers SELECT * FROM customers_in ON CONFLICT (customer_id) DO NOTHING;

INSERT INTO products VALUES
    ('TOM-1KG', 'Tomatoes 1 kg', 45.00),
    ('ONI-1KG', 'Onions 1 kg', 40.00),
    ('MLK-1L', 'Milk 1 L', 68.00),
    ('BRD-400G', 'Bread 400 g', 55.00),
    ('EGG-12', 'Eggs (12)', 99.00);

-- orders come from fde-clean's output (already validated by Pydantic)
CREATE TEMP TABLE orders_in (
    order_id bigint, order_date date, customer_id text, store_id text,
    city text, status text, amount numeric(10, 2)
);
\copy orders_in FROM 'data/clean/orders_clean.csv' WITH (FORMAT csv, HEADER)
INSERT INTO orders (order_id, order_date, customer_id, store_id, status, amount)
SELECT order_id, order_date, customer_id, store_id, status, amount FROM orders_in;

SELECT (SELECT count(*) FROM stores) AS stores,
       (SELECT count(*) FROM customers) AS customers,
       (SELECT count(*) FROM products) AS products,
       (SELECT count(*) FROM orders) AS orders;
