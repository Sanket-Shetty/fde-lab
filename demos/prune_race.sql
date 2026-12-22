-- November only: one big file vs. month folders
.mode list
.headers off
.timer on
SELECT 'one file', count(*) FROM 'data/big/orders_big.parquet'
WHERE order_date >= DATE '2026-11-01';
SELECT 'folders', count(*) FROM 'data/lake/orders_by_month/*/*/*.parquet'
WHERE year = 2026 AND month = 11;
