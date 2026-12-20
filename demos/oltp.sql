-- OLTP: the FreshCart app database. Many tiny reads & writes, one order at a time.
CREATE TABLE IF NOT EXISTS orders (
    order_id    INTEGER PRIMARY KEY,
    customer_id TEXT    NOT NULL,
    store_id    TEXT    NOT NULL,
    status      TEXT    NOT NULL CHECK (status IN ('pending', 'delivered', 'cancelled', 'returned')),
    amount      REAL    CHECK (amount >= 0),
    updated_at  TEXT    NOT NULL DEFAULT (datetime('now'))
);

-- A customer places an order (INSERT one row)
INSERT INTO orders (order_id, customer_id, store_id, status, amount)
VALUES (2001, 'C010', 'FC-01', 'pending', 480.00);

-- The rider delivers it (UPDATE one row, inside a transaction)
BEGIN;
UPDATE orders SET status = 'delivered', updated_at = datetime('now') WHERE order_id = 2001;
COMMIT;

-- The app shows the customer their order (look up one row by its key)
SELECT order_id, status, amount FROM orders WHERE order_id = 2001;

-- The database refuses bad data
INSERT INTO orders (order_id, customer_id, store_id, status, amount)
VALUES (2002, 'C011', 'FC-02', 'refunded', 99.00);
