-- One day of orders: can the reader skip row groups?
.mode list
.headers off
.timer on
SELECT 'unsorted', count(*) FROM 'data/big/orders_big.parquet'    WHERE order_date = DATE '2026-11-03';
SELECT 'sorted',   count(*) FROM 'data/big/orders_sorted.parquet' WHERE order_date = DATE '2026-11-03';
