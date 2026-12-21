-- Terminal 1: change an order inside a transaction, and don't commit yet
BEGIN;
UPDATE app.orders SET status = 'delivered' WHERE order_id = 1106;
SELECT pg_sleep(10);  -- pretend we're busy; the row stays locked until COMMIT
COMMIT;
