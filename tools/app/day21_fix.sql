-- 22 Nov 2026, 09:15: the app team's correction. updated_at moves, so our sync will see it.
BEGIN;
UPDATE app.orders SET amount = amount / 100, updated_at = '2026-11-22 09:15+05:30'
WHERE order_date = '2026-11-21' AND amount > 0;
-- Bengaluru's tills are back and send yesterday's orders.
INSERT INTO app.orders (order_id, order_date, customer_id, store_id, status, amount, updated_at)
SELECT 1700 + n, '2026-11-21', 'C' || lpad((1 + n * 7 % 40)::text, 3, '0'), 'FC-03',
       'delivered', 180 + n * 97 % 1150, '2026-11-22 09:15+05:30'
FROM generate_series(1, 33) AS n
WHERE 1 + n % 5 = 3;
COMMIT;
