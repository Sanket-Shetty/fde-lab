-- The analyst's question: delivered revenue per city, over every order.
SELECT city, count(*) AS orders, round(sum(amount), 2) AS revenue
FROM orders_big
WHERE status = 'delivered'
GROUP BY city
ORDER BY revenue DESC;
