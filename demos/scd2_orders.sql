-- C034's orders: each one points to the customer version valid on its date
SELECT f.order_id, d.full_date, c.customer_key, c.city AS city_then,
       f.delivered_revenue
FROM dw.fct_orders AS f
JOIN dw.dim_date AS d USING (date_key)
JOIN dw.dim_customer AS c USING (customer_key)
WHERE c.customer_id = 'C034'
ORDER BY d.full_date;

-- Two questions, two answers
SELECT 'as it was (history)' AS view, sum(f.delivered_revenue) FILTER (WHERE c.city = 'Pune') AS pune_customer_revenue
FROM dw.fct_orders AS f JOIN dw.dim_customer AS c USING (customer_key)
UNION ALL
SELECT 'as it is (current)', sum(f.delivered_revenue) FILTER (WHERE cur.city = 'Pune')
FROM dw.fct_orders AS f
JOIN dw.dim_customer AS c USING (customer_key)
JOIN dw.dim_customer AS cur ON cur.customer_id = c.customer_id AND cur.is_current;
