-- FreshCart warehouse (chapter 13): staging, pipeline state and a mart.
-- Run: psql -d freshcart_wh -f sql/wh/schema.sql   (safe to re-run)
CREATE SCHEMA IF NOT EXISTS stg;   -- typed copies of source tables
CREATE SCHEMA IF NOT EXISTS etl;   -- the pipeline's own bookkeeping
CREATE SCHEMA IF NOT EXISTS mart;  -- business-ready tables and views

CREATE TABLE IF NOT EXISTS stg.orders (
    order_id    bigint PRIMARY KEY,
    order_date  date NOT NULL,
    customer_id text NOT NULL,
    store_id    text NOT NULL,
    status      text NOT NULL,
    amount      numeric(10, 2),
    updated_at  timestamptz NOT NULL,             -- copied from the source
    _synced_at  timestamptz NOT NULL DEFAULT now() -- when we last wrote it
);

-- Small tables, copied in full on every run by fde-copy-dims (chapter 15).
CREATE TABLE IF NOT EXISTS stg.stores (
    store_id  text PRIMARY KEY,
    city      text NOT NULL,
    opened_on date NOT NULL
);
CREATE TABLE IF NOT EXISTS stg.customers (
    customer_id text PRIMARY KEY,
    name        text NOT NULL,
    email       text,
    city        text NOT NULL,
    signup_date date NOT NULL
);

-- One row per source: how far we have read.
CREATE TABLE IF NOT EXISTS etl.watermarks (
    source      text PRIMARY KEY,
    watermark   timestamptz NOT NULL,
    last_run_at timestamptz NOT NULL DEFAULT now(),
    rows_read   integer NOT NULL DEFAULT 0
);

CREATE OR REPLACE VIEW mart.store_day AS
SELECT order_date, store_id, count(*) AS orders,
       sum(amount) FILTER (WHERE status = 'delivered') AS revenue
FROM stg.orders
GROUP BY order_date, store_id;
