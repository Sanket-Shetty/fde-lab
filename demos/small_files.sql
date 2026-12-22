-- Over-partitioning: one folder per DAY and CITY (334 days x 5 cities)
COPY (SELECT * FROM 'data/big/orders_big.parquet')
    TO 'data/lake/orders_tiny' (FORMAT parquet, PARTITION_BY (order_date, city), OVERWRITE_OR_IGNORE);
