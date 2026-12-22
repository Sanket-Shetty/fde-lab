-- Test the grain: every order must appear exactly once in fct_orders
SELECT count(*) AS fact_rows, count(DISTINCT order_id) AS distinct_orders
FROM dw.fct_orders;

-- What if we forget the valid_from / valid_to condition in the join?
SELECT count(*) AS rows_with_bad_join
FROM app.orders AS o
JOIN dw.dim_customer AS c ON c.customer_id = o.customer_id;
