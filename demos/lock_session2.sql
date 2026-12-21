-- Terminal 2 (while terminal 1 is still busy)
SELECT order_id, status FROM app.orders WHERE order_id = 1106;  -- readers aren't blocked
SELECT pid, state, wait_event_type, left(query, 40) AS query
FROM pg_stat_activity WHERE datname = 'freshcart' AND pid <> pg_backend_pid();
SET lock_timeout = '3s';
UPDATE app.orders SET amount = 999 WHERE order_id = 1106;  -- writers wait for the lock
