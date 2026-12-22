-- DuckDB reads the nested file as ONE row; deliveries is a list of structs
SELECT supplier, generated_at, len(deliveries) AS deliveries
FROM read_json('data/freshcart_raw/supplier/deliveries_2026-11-03.json');
