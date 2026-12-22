-- Same question as the star query, no joins needed
SELECT region, is_weekend, count(*) AS orders, sum(delivered_revenue) AS revenue
FROM dw.obt_orders
GROUP BY region, is_weekend
ORDER BY region, is_weekend;
