-- 21 Nov 2026: app release 3.1 goes wrong in two ways.
--  1. It saves amounts in paise instead of rupees (100 times too big).
--  2. Bengaluru's (FC-03) tills go offline: no orders from that store.
INSERT INTO app.orders (order_id, order_date, customer_id, store_id, status, amount, updated_at)
SELECT
    1700 + n,
    '2026-11-21',
    'C' || lpad((1 + n * 7 % 40)::text, 3, '0'),
    'FC-0' || (1 + n % 5),
    CASE WHEN n % 11 = 0 THEN 'cancelled' ELSE 'delivered' END,
    CASE WHEN n % 11 = 0 THEN 0 ELSE (180 + n * 97 % 1150) * 100 END,   -- paise!
    timestamptz '2026-11-21 09:00+05:30' + n * interval '20 minutes'
FROM generate_series(1, 33) AS n
WHERE 1 + n % 5 <> 3;
