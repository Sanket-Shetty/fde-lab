-- Same question, five formats: delivered revenue for all of 2026
.mode list
.headers off
.timer on
SELECT 'csv',     round(sum(amount), 2) FROM 'data/big/orders_big.csv'      WHERE status = 'delivered';
SELECT 'csv.gz',  round(sum(amount), 2) FROM 'data/big/orders_big.csv.gz'   WHERE status = 'delivered';
SELECT 'jsonl',   round(sum(amount), 2) FROM 'data/big/orders_big.jsonl'    WHERE status = 'delivered';
SELECT 'parquet', round(sum(amount), 2) FROM 'data/big/orders_big.parquet'  WHERE status = 'delivered';
SELECT 'zstd',    round(sum(amount), 2) FROM 'data/big/orders_zstd.parquet' WHERE status = 'delivered';
