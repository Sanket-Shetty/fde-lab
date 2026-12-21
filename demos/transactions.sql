SET search_path TO app;

-- 1. No transaction: the second item fails, but the order is already saved
INSERT INTO orders (order_id, customer_id, store_id, amount) VALUES (2001, 'C005', 'FC-02', 223.00);
INSERT INTO order_items VALUES (2001, 'MLK-1L', 2, 68.00);
INSERT INTO order_items VALUES (2001, 'BUTTER-100G', 1, 87.00);
SELECT order_id, amount, (SELECT count(*) FROM order_items i WHERE i.order_id = o.order_id) AS items
FROM orders AS o WHERE order_id = 2001;
DELETE FROM orders WHERE order_id = 2001;  -- clean up (ON DELETE CASCADE removes its item)

-- 2. Transaction: all or nothing
BEGIN;
INSERT INTO orders (order_id, customer_id, store_id, amount) VALUES (2002, 'C005', 'FC-02', 223.00);
INSERT INTO order_items VALUES (2002, 'MLK-1L', 2, 68.00);
INSERT INTO order_items VALUES (2002, 'BUTTER-100G', 1, 87.00);
INSERT INTO order_items VALUES (2002, 'BRD-400G', 1, 55.00);
COMMIT;
SELECT count(*) AS order_2002_rows FROM orders WHERE order_id = 2002;

-- 3. ROLLBACK: your undo button (an UPDATE with no WHERE!)
BEGIN;
UPDATE orders SET status = 'cancelled';
SELECT status, count(*) FROM orders GROUP BY status;
ROLLBACK;
SELECT status, count(*) FROM orders GROUP BY status ORDER BY status;

-- 4. The happy path
BEGIN;
INSERT INTO orders (customer_id, store_id, status, amount)
VALUES ('C005', 'FC-02', 'pending', 191.00)
RETURNING order_id;
INSERT INTO order_items VALUES (currval('orders_order_id_seq'), 'MLK-1L', 2, 68.00),
                               (currval('orders_order_id_seq'), 'BRD-400G', 1, 55.00);
COMMIT;
SELECT o.order_id, o.amount, sum(i.quantity * i.unit_price) AS items_total
FROM orders AS o JOIN order_items AS i USING (order_id)
GROUP BY o.order_id, o.amount;
