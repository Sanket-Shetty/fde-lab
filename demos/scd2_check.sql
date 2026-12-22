SELECT customer_key, customer_id, city, email, valid_from, valid_to, is_current
FROM dw.dim_customer
WHERE customer_id IN ('C019', 'C034')
ORDER BY customer_id, valid_from;
