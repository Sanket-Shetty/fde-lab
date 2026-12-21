SET search_path TO app;
INSERT INTO stores VALUES ('FC-01', 'Mumbai', '2020-01-15');
-- each of these breaks one rule
INSERT INTO stores VALUES ('FC-01', 'Pune', '2021-02-15');
INSERT INTO stores VALUES ('Store 9', 'Pune', '2021-02-15');
INSERT INTO stores (store_id, city) VALUES ('FC-02', 'Pune');
INSERT INTO customers VALUES ('C001', 'Customer 1', 'user1@mail.com', 'Pune', '2026-04-14');
INSERT INTO customers VALUES ('C002', 'Customer 2', 'user1@mail.com', 'Pune', '2026-09-02');
INSERT INTO orders (customer_id, store_id, status, amount)
VALUES ('C001', 'FC-01', 'refunded', 310.50);
INSERT INTO orders (customer_id, store_id, amount) VALUES ('C999', 'FC-01', 310.50);
-- a good one: the defaults fill order_id, order_date, status and created_at
INSERT INTO orders (customer_id, store_id, amount) VALUES ('C001', 'FC-01', 310.50)
RETURNING order_id, order_date, status, amount;
DELETE FROM customers WHERE customer_id = 'C001';
