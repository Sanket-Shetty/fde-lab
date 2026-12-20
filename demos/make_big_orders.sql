-- Make 2 million fake orders (a year of FreshCart at scale) for the OLTP vs OLAP race.
CREATE OR REPLACE TABLE orders_big AS
SELECT
    i AS order_id,
    DATE '2026-01-01' + CAST(floor(random() * 334) AS INTEGER) AS order_date,
    'C' || lpad(CAST(CAST(1 + floor(random() * 500) AS INTEGER) AS VARCHAR), 3, '0') AS customer_id,
    ['Mumbai', 'Pune', 'Bengaluru', 'Delhi', 'Hyderabad'][1 + CAST(floor(random() * 5) AS INTEGER)] AS city,
    ['delivered', 'delivered', 'delivered', 'cancelled', 'returned'][1 + CAST(floor(random() * 5) AS INTEGER)] AS status,
    round(50 + random() * 1450, 2) AS amount
FROM range(1, 2000001) AS t(i);

COPY orders_big TO 'data/big/orders_big.csv' (HEADER);
SELECT count(*) AS order_rows, min(order_date) AS first_day, max(order_date) AS last_day FROM orders_big;
