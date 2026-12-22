-- Hive-style partitions: one folder per year and month
COPY (SELECT *, year(order_date) AS year, month(order_date) AS month
      FROM 'data/big/orders_big.parquet')
    TO 'data/lake/orders_by_month' (FORMAT parquet, PARTITION_BY (year, month), OVERWRITE_OR_IGNORE);
