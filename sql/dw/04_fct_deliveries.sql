-- fct_delivery_lines. Grain: ONE ROW PER SKU PER SUPPLIER DELIVERY. Safe to re-run.
-- Run: psql -d freshcart -f sql/dw/04_fct_deliveries.sql
\set deliveries `cat data/freshcart_raw/supplier/deliveries_2026-11-03.json`

CREATE TABLE IF NOT EXISTS dw.fct_delivery_lines (
    delivery_id text NOT NULL,
    date_key    int NOT NULL REFERENCES dw.dim_date,
    store_key   int NOT NULL REFERENCES dw.dim_store,
    sku         text NOT NULL,
    quantity    int NOT NULL,
    unit_cost   numeric(10, 2) NOT NULL,
    line_cost   numeric(12, 2) NOT NULL,
    PRIMARY KEY (delivery_id, sku)
);

TRUNCATE dw.fct_delivery_lines;
INSERT INTO dw.fct_delivery_lines
SELECT d ->> 'delivery_id',
       to_char((d ->> 'delivered_at')::timestamptz AT TIME ZONE 'Asia/Kolkata',
               'YYYYMMDD')::int,          -- the store's local day, not UTC
       s.store_key,
       i ->> 'sku',
       (i ->> 'qty')::int,
       (i ->> 'unit_price')::numeric(10, 2),
       (i ->> 'qty')::int * (i ->> 'unit_price')::numeric(10, 2)
FROM jsonb_array_elements((:'deliveries')::jsonb -> 'deliveries') AS d
CROSS JOIN jsonb_array_elements(d -> 'items') AS i      -- one row per item
JOIN dw.dim_store AS s ON s.store_id = d ->> 'store_id';

SELECT * FROM dw.fct_delivery_lines ORDER BY delivery_id, sku;
