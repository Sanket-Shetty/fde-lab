-- RIGHT: "drill across". Bring each fact to the same grain (store x day), then join.
WITH sales AS (
    SELECT date_key, store_key, sum(delivered_revenue) AS revenue
    FROM dw.fct_orders GROUP BY date_key, store_key
), supply AS (
    SELECT date_key, store_key, sum(line_cost) AS supply_cost
    FROM dw.fct_delivery_lines GROUP BY date_key, store_key
)
SELECT s.store_id, sales.revenue, coalesce(supply.supply_cost, 0) AS supply_cost
FROM sales
LEFT JOIN supply USING (date_key, store_key)
JOIN dw.dim_store AS s USING (store_key)
WHERE sales.date_key = 20261103
ORDER BY s.store_id;
