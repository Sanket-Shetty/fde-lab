-- One customer's order history: the app runs this on every profile page
EXPLAIN ANALYZE
SELECT count(*) AS orders, sum(amount) AS spent
FROM app.orders_big
WHERE customer_id = 'C265';
