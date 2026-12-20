-- Load the same 2 million orders into SQLite (a row-store, OLTP database).
CREATE TABLE orders_big (
    order_id INTEGER PRIMARY KEY, order_date TEXT, customer_id TEXT,
    city TEXT, status TEXT, amount REAL
);
.import --csv --skip 1 data/big/orders_big.csv orders_big
SELECT count(*) AS order_rows FROM orders_big;
