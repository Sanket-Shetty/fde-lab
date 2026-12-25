-- MERGE (SQL standard, Postgres 15+): match, then decide per row. Rolled back: a demo.
BEGIN;
MERGE INTO stg.orders AS t
USING (VALUES (1106, 'delivered', 640.00, timestamptz '2026-11-05 10:30+05:30'),
              (1199, 'pending', NULL, timestamptz '2026-11-05 12:00+05:30'))
      AS s (order_id, status, amount, updated_at)
ON t.order_id = s.order_id
WHEN MATCHED AND t.updated_at < s.updated_at THEN
    UPDATE SET status = s.status, amount = s.amount, updated_at = s.updated_at
WHEN NOT MATCHED THEN
    INSERT (order_id, order_date, customer_id, store_id, status, amount, updated_at)
    VALUES (s.order_id, '2026-11-05', 'C001', 'FC-01', s.status, s.amount, s.updated_at);
ROLLBACK;
