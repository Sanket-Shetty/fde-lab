-- Same batch, de-duplicated first: keep the newest version of each order.
BEGIN;
CREATE TEMP TABLE stage (LIKE stg.orders INCLUDING DEFAULTS) ON COMMIT DROP;
INSERT INTO stage (order_id, order_date, customer_id, store_id, status, amount, updated_at) VALUES
    (1106, '2026-11-04', 'C012', 'FC-04', 'pending', NULL, '2026-11-04 22:00+05:30'),
    (1106, '2026-11-04', 'C012', 'FC-04', 'delivered', 640.00, '2026-11-05 10:30+05:30');
SELECT DISTINCT ON (order_id) order_id, status, amount, updated_at
FROM stage
ORDER BY order_id, updated_at DESC;  -- DISTINCT ON keeps the first row per order_id
ROLLBACK;
