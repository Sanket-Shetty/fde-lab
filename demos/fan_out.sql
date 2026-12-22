-- WRONG: joining two facts directly multiplies rows (a "fan-out")
SELECT s.store_id,
       sum(o.delivered_revenue) AS revenue,
       sum(l.line_cost) AS supply_cost
FROM dw.fct_orders AS o
JOIN dw.fct_delivery_lines AS l USING (date_key, store_key)
JOIN dw.dim_store AS s USING (store_key)
WHERE o.date_key = 20261103
GROUP BY s.store_id ORDER BY s.store_id;
