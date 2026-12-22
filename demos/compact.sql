-- Compaction: read the 1,670 tiny files, rewrite them as one file per month
COPY (SELECT *, year(order_date) AS year, month(order_date) AS month
      FROM 'data/lake/orders_tiny/*/*/*.parquet')
    TO 'data/lake/orders_compacted' (FORMAT parquet, PARTITION_BY (year, month), OVERWRITE_OR_IGNORE);

SELECT count(*) AS files FROM glob('data/lake/orders_compacted/*/*/*.parquet');
SELECT count(*) AS orders, round(sum(amount), 2) AS amount FROM 'data/lake/orders_compacted/*/*/*.parquet';
