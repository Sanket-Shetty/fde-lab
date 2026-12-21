-- 1. Money: float vs numeric (remember the Chapter 6 rounding bug?)
SELECT 0.1::float8 + 0.2::float8 AS float_sum,
       0.1::numeric + 0.2::numeric AS numeric_sum;
SELECT sum(0.1::float8) AS float_total, sum(0.1::numeric) AS numeric_total
FROM generate_series(1, 1000);

-- 2. Integers have limits
SELECT 2147483647::integer + 1;
SELECT 2147483647::bigint + 1 AS big;

-- 3. Dates are checked
SELECT '2026-11-30'::date + 1 AS next_day;
SELECT '2026-11-31'::date;

-- 4. timestamptz stores an exact moment, shows it in your time zone
SELECT '2026-11-03T05:30:00Z'::timestamptz AS delivered_at;

-- 5. jsonb: JSON you can query
SELECT '{"sku": "TOM-1KG", "qty": 40}'::jsonb ->> 'sku' AS sku;
