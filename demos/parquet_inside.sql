-- 1. The schema travels inside the file (CSV has none)
SELECT name, type, converted_type FROM parquet_schema('data/big/orders_big.parquet');

-- 2. Row groups: how many, and how many rows each
SELECT count(DISTINCT row_group_id) AS row_groups,
       min(row_group_num_rows) AS min_rows, max(row_group_num_rows) AS max_rows
FROM parquet_metadata('data/big/orders_big.parquet');

-- 3. Each column chunk stores its own encoding, compression and min/max
SELECT row_group_id, path_in_schema AS col, compression, encodings, stats_min, stats_max,
       total_compressed_size AS bytes
FROM parquet_metadata('data/big/orders_big.parquet')
WHERE row_group_id = 0;
