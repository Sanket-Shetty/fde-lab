-- Write the same 2 million orders in five formats (run against data/big/orders.duckdb)
COPY orders_big TO 'data/big/orders_big.csv.gz' (HEADER, COMPRESSION gzip);
COPY orders_big TO 'data/big/orders_big.jsonl' (FORMAT json);          -- JSON Lines
COPY orders_big TO 'data/big/orders_big.parquet' (FORMAT parquet);     -- snappy (default)
COPY orders_big TO 'data/big/orders_zstd.parquet' (FORMAT parquet, COMPRESSION zstd);
COPY orders_big TO 'data/big/orders_raw.parquet' (FORMAT parquet, COMPRESSION uncompressed);
