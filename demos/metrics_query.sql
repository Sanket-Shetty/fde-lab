-- 1. Additive measures (orders, revenue) can be summed across any dimension
SELECT region,
       sum(orders) AS orders,
       sum(revenue) AS revenue,
       round(sum(revenue) / sum(delivered_orders), 2) AS naive_aov  -- a trap!
FROM dw.metrics_store_day
GROUP BY region ORDER BY region;

-- 2. Average order value is NOT additive: compute it from the facts
SELECT s.region,
       count(f.amount) FILTER (WHERE f.status = 'delivered') AS orders_with_amount,
       round(avg(f.amount) FILTER (WHERE f.status = 'delivered'), 2) AS true_aov
FROM dw.fct_orders AS f
JOIN dw.dim_store AS s USING (store_key)
GROUP BY s.region ORDER BY s.region;
