-- FreshCart app release 3.0: orders can carry a coupon code.
ALTER TABLE app.orders ADD COLUMN coupon_code text;
INSERT INTO app.orders
    (order_id, order_date, customer_id, store_id, status, amount, coupon_code, updated_at)
VALUES (1116, '2026-11-07', 'C019', 'FC-01', 'delivered', 699.00, 'DIWALI50', '2026-11-07 08:30+05:30');
