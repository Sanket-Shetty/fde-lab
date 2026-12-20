-- Raw zone: the raw orders as Parquet, one folder per day (Hive-style partitions)
COPY raw.orders TO 'data/lake/raw/orders'
    (FORMAT parquet, PARTITION_BY (order_date), OVERWRITE_OR_IGNORE);

-- Curated zone: the business-ready mart
COPY marts.revenue_by_city TO 'data/lake/curated/revenue_by_city.parquet' (FORMAT parquet);

-- Query the files directly: the folder names become an order_date column
SELECT order_date, count(*) AS rows
FROM read_parquet('data/lake/raw/orders/*/*.parquet', hive_partitioning = true)
GROUP BY ALL
ORDER BY ALL;
