-- Is "city" in the orders export redundant? It should always equal the store's city.
CREATE TEMP TABLE orders_in (
    order_id bigint, order_date date, customer_id text, store_id text,
    city text, status text, amount numeric(10, 2)
);
\copy orders_in FROM 'data/clean/orders_clean.csv' WITH (FORMAT csv, HEADER)
SELECT store_id, city, count(*) AS orders
FROM orders_in
GROUP BY store_id, city
ORDER BY store_id;
