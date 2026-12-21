-- Rebuild the report from the normalised tables: the city now comes from stores
SELECT s.city,
       count(*) AS orders,
       sum(o.amount) AS revenue
FROM app.orders AS o
JOIN app.stores AS s USING (store_id)
WHERE o.status = 'delivered'
GROUP BY s.city
ORDER BY revenue DESC;
