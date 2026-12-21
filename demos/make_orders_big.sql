-- 2 million fake orders to make a slow query (takes a few seconds)
\timing on
SET search_path TO app;
DROP TABLE IF EXISTS orders_big;
SELECT setseed(0.42);
CREATE TABLE orders_big AS
SELECT i AS order_id,
       DATE '2026-01-01' + (random() * 333)::int AS order_date,
       'C' || lpad((1 + floor(random() * 500))::int::text, 3, '0') AS customer_id,
       'FC-0' || (1 + floor(random() * 5))::int AS store_id,
       round((50 + random() * 1500)::numeric, 2) AS amount
FROM generate_series(1, 2000000) AS i;
ALTER TABLE orders_big ADD PRIMARY KEY (order_id);
ANALYZE orders_big;
