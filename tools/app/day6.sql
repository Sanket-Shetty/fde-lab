-- What happened on 6 Nov 2026.
BEGIN;
INSERT INTO app.orders (order_id, order_date, customer_id, store_id, status, amount, updated_at) VALUES
    (1113, '2026-11-06', 'C011', 'FC-02', 'delivered', 980.00, '2026-11-06 09:45+05:30'),
    (1114, '2026-11-06', 'C027', 'FC-04', 'delivered', 415.00, '2026-11-06 13:20+05:30'),
    (1115, '2026-11-06', 'C036', 'FC-05', 'pending', NULL, '2026-11-06 17:05+05:30');
COMMIT;
-- Support refunds 50 rupees on order 1105 with a quick fix... forgetting updated_at.
UPDATE app.orders SET amount = amount - 50 WHERE order_id = 1105;
-- Order 1112 was a staff test order (1 rupee). Someone deletes it.
DELETE FROM app.orders WHERE order_id = 1112;
