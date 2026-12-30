-- Test the automatic matches the same way: how many agree with the orders?
SELECT m.method, count(DISTINCT m.account_no) AS accounts, count(*) AS orders,
       count(*) FILTER (WHERE m.customer_id <> o.customer_id) AS disagree
FROM ref.customer_map AS m
JOIN analytics.stg_finance__sales AS s USING (account_no)
JOIN stg.orders AS o USING (order_id)
WHERE m.status = 'auto'
GROUP BY 1
ORDER BY 1;
