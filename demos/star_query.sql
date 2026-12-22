-- A typical star query: facts in the middle, filter and group by dimensions
SELECT d.full_date, d.day_name, s.region,
       count(*) AS orders,
       sum(f.delivered_revenue) AS revenue
FROM dw.fct_orders AS f
JOIN dw.dim_date  AS d USING (date_key)
JOIN dw.dim_store AS s USING (store_key)
GROUP BY d.full_date, d.day_name, s.region
ORDER BY d.full_date, s.region;
