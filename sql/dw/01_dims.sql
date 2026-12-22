-- Warehouse dimensions: date and store. Safe to re-run.
-- Run: psql -d freshcart -f sql/dw/01_dims.sql
CREATE SCHEMA IF NOT EXISTS dw;

-- dim_date: one row per calendar day, built once, never from source data
DROP TABLE IF EXISTS dw.dim_date CASCADE;
CREATE TABLE dw.dim_date AS
SELECT to_char(d, 'YYYYMMDD')::int AS date_key,  -- e.g. 20261103
       d::date                     AS full_date,
       to_char(d, 'FMDay')         AS day_name,
       extract(isodow FROM d)::int AS day_of_week,  -- 1 = Monday
       extract(isodow FROM d) IN (6, 7) AS is_weekend,
       extract(week FROM d)::int   AS iso_week,
       extract(month FROM d)::int  AS month_num,
       to_char(d, 'FMMonth')       AS month_name,
       extract(quarter FROM d)::int AS quarter,
       extract(year FROM d)::int   AS year
FROM generate_series(DATE '2026-01-01', DATE '2027-12-31', INTERVAL '1 day') AS d;
ALTER TABLE dw.dim_date ADD PRIMARY KEY (date_key);

-- dim_store: one row per store (SCD Type 1: changes simply overwrite)
DROP TABLE IF EXISTS dw.dim_store CASCADE;
CREATE TABLE dw.dim_store (
    store_key  int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,  -- surrogate key
    store_id   text NOT NULL UNIQUE,                            -- natural key
    city       text NOT NULL,
    region     text NOT NULL,
    opened_on  date NOT NULL
);
INSERT INTO dw.dim_store (store_id, city, region, opened_on)
SELECT store_id, city,
       CASE WHEN city IN ('Mumbai', 'Pune') THEN 'West'
            WHEN city IN ('Bengaluru', 'Hyderabad') THEN 'South'
            ELSE 'North' END,
       opened_on
FROM app.stores
ORDER BY store_id;
