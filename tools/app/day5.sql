-- What the FreshCart app did on 5 Nov 2026 (the app sets updated_at itself).
BEGIN;
INSERT INTO app.orders (order_id, order_date, customer_id, store_id, status, amount, updated_at) VALUES
    (1107, '2026-11-05', 'C003', 'FC-01', 'delivered', 540.00, '2026-11-05 09:10+05:30'),
    (1108, '2026-11-05', 'C021', 'FC-02', 'delivered', 1320.00, '2026-11-05 10:05+05:30'),
    (1109, '2026-11-05', 'C008', 'FC-03', 'pending', NULL, '2026-11-05 12:40+05:30'),
    (1110, '2026-11-05', 'C030', 'FC-04', 'delivered', 760.00, '2026-11-05 15:25+05:30'),
    (1111, '2026-11-05', 'C014', 'FC-05', 'cancelled', 0.00, '2026-11-05 18:00+05:30'),
    (1112, '2026-11-05', 'C001', 'FC-01', 'delivered', 1.00, '2026-11-05 19:30+05:30');
-- Yesterday's pending order was delivered this morning.
UPDATE app.orders SET status = 'delivered', amount = 640.00, updated_at = '2026-11-05 10:30+05:30'
WHERE order_id = 1106;
-- A late arrival: Bengaluru's (FC-03) offline till finally synced an order from 2 Nov.
INSERT INTO app.orders (order_id, order_date, customer_id, store_id, status, amount, updated_at)
VALUES (1098, '2026-11-02', 'C025', 'FC-03', 'delivered', 455.00, '2026-11-05 11:00+05:30');
COMMIT;
