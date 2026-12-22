EXPLAIN
SELECT count(*) FROM 'data/lake/orders_by_month/*/*/*.parquet'
WHERE year = 2026 AND month = 11;
