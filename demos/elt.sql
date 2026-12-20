-- ELT inside a warehouse on your laptop (DuckDB): Extract + Load raw, then Transform with SQL.
CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS marts;

-- E + L: land the files exactly as they arrived (every column as text, plus the file name)
CREATE OR REPLACE TABLE raw.orders AS
SELECT * FROM read_csv('data/freshcart_raw/orders/orders_*.csv', all_varchar = true, filename = true);
CREATE OR REPLACE TABLE raw.stores AS
SELECT * FROM read_csv('data/freshcart_raw/stores.csv', all_varchar = true);

-- T1: staging = typed + standardised, with a reason for every rejected row
CREATE OR REPLACE VIEW staging.orders AS
WITH typed AS (
    SELECT
        TRY_CAST(o.order_id AS INTEGER) AS order_id,
        TRY_CAST(o.order_date AS DATE) AS order_date,
        trim(o.customer_id) AS customer_id,
        trim(o.store_id) AS store_id,
        CASE lower(trim(o.city))
            WHEN 'mumbai' THEN 'Mumbai' WHEN 'pune' THEN 'Pune'
            WHEN 'bangalore' THEN 'Bengaluru' WHEN 'bengaluru' THEN 'Bengaluru'
            WHEN 'delhi' THEN 'Delhi' WHEN 'new delhi' THEN 'Delhi'
            WHEN 'hyderabad' THEN 'Hyderabad'
        END AS city,
        lower(trim(o.status)) AS status,
        CASE WHEN trim(coalesce(o.amount, '')) IN ('', 'NULL') THEN NULL
             ELSE replace(trim(o.amount), ',', '') END AS amount_text,
        o.filename
    FROM raw.orders AS o
)
SELECT
    t.* EXCLUDE (amount_text),
    TRY_CAST(t.amount_text AS DECIMAL(10, 2)) AS amount,
    CASE
        WHEN t.city IS NULL THEN 'unknown city'
        WHEN t.status NOT IN ('delivered', 'cancelled', 'returned', 'pending') THEN 'bad status'
        WHEN t.amount_text IS NOT NULL AND TRY_CAST(t.amount_text AS DECIMAL(10, 2)) IS NULL
            THEN 'bad amount'
        WHEN s.city IS DISTINCT FROM t.city THEN 'store not in city'
    END AS reject_reason
FROM typed AS t
LEFT JOIN raw.stores AS s ON s.store_id = t.store_id;

-- T2: clean orders = valid rows, first copy of each order_id
CREATE OR REPLACE TABLE staging.orders_clean AS
SELECT * EXCLUDE (reject_reason, filename)
FROM staging.orders
WHERE reject_reason IS NULL
QUALIFY row_number() OVER (PARTITION BY order_id ORDER BY filename) = 1;

-- T3: a mart = the business answer, ready for Power BI
CREATE OR REPLACE TABLE marts.revenue_by_city AS
SELECT city, sum(amount) AS delivered_revenue, count(*) AS delivered_orders
FROM staging.orders_clean
WHERE status = 'delivered' AND amount IS NOT NULL
GROUP BY city
ORDER BY delivered_revenue DESC;
