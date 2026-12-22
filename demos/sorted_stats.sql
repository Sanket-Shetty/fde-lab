-- Sort by date before writing, then compare the order_date min/max per row group
COPY (SELECT * FROM 'data/big/orders_big.parquet' ORDER BY order_date)
    TO 'data/big/orders_sorted.parquet' (FORMAT parquet);

SELECT 'unsorted' AS file, row_group_id, stats_min, stats_max
FROM parquet_metadata('data/big/orders_big.parquet')
WHERE path_in_schema = 'order_date' AND row_group_id < 3
UNION ALL
SELECT 'sorted', row_group_id, stats_min, stats_max
FROM parquet_metadata('data/big/orders_sorted.parquet')
WHERE path_in_schema = 'order_date' AND row_group_id < 3
ORDER BY file DESC, row_group_id;
