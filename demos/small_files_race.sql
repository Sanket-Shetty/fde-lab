-- Same full-year question: 11 month files vs 1,670 tiny files
.mode list
.headers off
.timer on
SELECT 'month files', round(sum(amount), 2) FROM 'data/lake/orders_by_month/*/*/*.parquet'
WHERE status = 'delivered';
SELECT 'tiny files',  round(sum(amount), 2) FROM 'data/lake/orders_tiny/*/*/*.parquet'
WHERE status = 'delivered';
