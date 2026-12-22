-- FreshCart lake: raw CSV/JSON -> typed, partitioned Parquet. Safe to re-run.
-- Run from the repo root: mkdir -p data/lake/freshcart && duckdb < sql/lake/build_lake.sql
-- Needs: uv run fde-clean (orders_clean.csv) and the iconv step (products_utf8.csv)

-- 1. Orders: one folder per year and month
COPY (SELECT *, year(order_date) AS year, month(order_date) AS month
      FROM read_csv('data/clean/orders_clean.csv'))
    TO 'data/lake/freshcart/orders' (FORMAT parquet, COMPRESSION zstd,
        PARTITION_BY (year, month), OVERWRITE_OR_IGNORE);

-- 2. Supplier deliveries: nested JSON flattened to one row per item (IST dates)
COPY (
    WITH d AS (SELECT unnest(deliveries) AS d
               FROM read_json('data/freshcart_raw/supplier/*.json'))
    SELECT d.delivery_id, d.store_id, d.delivered_at,
           (timezone('Asia/Kolkata', d.delivered_at))::date AS delivery_date,
           unnest(d.items, recursive := true),
           year(delivery_date) AS year, month(delivery_date) AS month
    FROM d)
    TO 'data/lake/freshcart/delivery_lines' (FORMAT parquet, COMPRESSION zstd,
        PARTITION_BY (year, month), OVERWRITE_OR_IGNORE);

-- 3. Products: small reference table, one file; hsn_code stays text
COPY (SELECT * FROM read_csv('data/clean/products_utf8.csv', types = {'hsn_code': 'VARCHAR'}))
    TO 'data/lake/freshcart/products.parquet' (FORMAT parquet, COMPRESSION zstd);

-- 4. Check: rows and totals must match the sources
SELECT 'orders' AS dataset, count(*) AS rows,
       round(sum(amount) FILTER (WHERE status = 'delivered'), 2) AS check_value  -- revenue
FROM 'data/lake/freshcart/orders/*/*/*.parquet'
UNION ALL
SELECT 'delivery_lines', count(*), sum(qty * unit_price)                         -- supply cost
FROM 'data/lake/freshcart/delivery_lines/*/*/*.parquet'
UNION ALL
SELECT 'products', count(*), NULL FROM 'data/lake/freshcart/products.parquet';
