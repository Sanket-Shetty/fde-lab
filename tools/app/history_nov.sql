-- FreshCart's orders for 7-20 Nov 2026: two normal weeks, so checks have a baseline.
-- Made-up data, but the same every time (md5 instead of random()).
INSERT INTO app.orders (order_id, order_date, customer_id, store_id, status, amount, updated_at)
SELECT
    1200 + row_number() OVER (ORDER BY day, n),
    day::date,
    'C' || lpad((1 + r1 % 40)::text, 3, '0'),
    'FC-0' || (1 + n % 5),                              -- every store, every day
    CASE WHEN r2 % 100 < 88 THEN 'delivered' WHEN r2 % 100 < 95 THEN 'cancelled' ELSE 'returned' END,
    CASE WHEN r2 % 100 BETWEEN 88 AND 94 THEN 0 ELSE 150 + r3 % 1250 END,
    day + interval '9 hours' + n * interval '20 minutes'
FROM (
    SELECT day, n,
           ('x' || substr(md5(day::date::text || n), 1, 7))::bit(28)::int AS r1,
           ('x' || substr(md5(day::date::text || n), 8, 7))::bit(28)::int AS r2,
           ('x' || substr(md5(day::date::text || n), 15, 7))::bit(28)::int AS r3
    FROM generate_series(timestamptz '2026-11-07 00:00+05:30', '2026-11-20 00:00+05:30', '1 day') AS day,
         generate_series(1, 36) AS n
    WHERE n <= 27 + extract(isodow FROM day)            -- busier towards the weekend
) AS x;
