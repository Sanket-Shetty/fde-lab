-- For the accounts in review: whose orders did they pay for? Order numbers don't misspell.
SELECT m.account_no, a.account_name, m.customer_id AS guess, m.score,
       o.customer_id AS orders_say, count(*) AS orders
FROM ref.customer_map AS m
JOIN raw.finance_customers AS a USING (account_no)
JOIN analytics.stg_finance__sales AS s USING (account_no)
JOIN stg.orders AS o USING (order_id)
WHERE m.status = 'review'
GROUP BY 1, 2, 3, 4, 5
ORDER BY 1, orders DESC;
