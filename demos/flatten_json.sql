-- Flatten: one row per delivery, then one row per item
WITH d AS (
    SELECT unnest(deliveries) AS d
    FROM read_json('data/freshcart_raw/supplier/deliveries_2026-11-03.json')
)
SELECT d.delivery_id, d.store_id, d.delivered_at,
       unnest(d.items, recursive := true)          -- sku, qty, unit_price columns
FROM d;
