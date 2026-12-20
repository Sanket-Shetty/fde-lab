-- 1. raw keeps the data exactly as it arrived (and which file it came from)
SELECT order_id, city, status, amount, parse_filename(filename) AS file
FROM raw.orders
WHERE order_id IN ('1002', '1101', '1105');

-- 2. what we built: three layers as schemas
SELECT table_schema, table_name, table_type
FROM information_schema.tables
ORDER BY ALL;

-- 3. rejected rows, each with a reason
SELECT order_id, city, status, amount, reject_reason
FROM staging.orders
WHERE reject_reason IS NOT NULL
ORDER BY order_id;

-- 4. clean rows and the mart
SELECT count(*) AS clean_rows FROM staging.orders_clean;
FROM marts.revenue_by_city;
