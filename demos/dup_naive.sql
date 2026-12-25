-- A batch holding the same order twice: an old and a new version of 1106.
BEGIN;
CREATE TEMP TABLE stage (LIKE stg.orders INCLUDING DEFAULTS) ON COMMIT DROP;
INSERT INTO stage (order_id, order_date, customer_id, store_id, status, amount, updated_at) VALUES
    (1106, '2026-11-04', 'C012', 'FC-04', 'pending', NULL, '2026-11-04 22:00+05:30'),
    (1106, '2026-11-04', 'C012', 'FC-04', 'delivered', 640.00, '2026-11-05 10:30+05:30');
-- Naive upsert: both rows try to update order 1106 in one statement.
INSERT INTO stg.orders (order_id, order_date, customer_id, store_id, status, amount, updated_at)
SELECT order_id, order_date, customer_id, store_id, status, amount, updated_at FROM stage
ON CONFLICT (order_id) DO UPDATE SET status = EXCLUDED.status, amount = EXCLUDED.amount;
ROLLBACK;
