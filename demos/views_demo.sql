SET search_path TO analytics;
SELECT * FROM revenue_by_city ORDER BY revenue DESC LIMIT 2;

-- a big new delivered order arrives in Pune
INSERT INTO app.orders (customer_id, store_id, status, amount)
VALUES ('C001', 'FC-02', 'delivered', 5000.00);

SELECT store_city, sum(amount) FROM orders_enriched
WHERE status = 'delivered' AND store_city = 'Pune' GROUP BY store_city;  -- view: fresh
SELECT * FROM revenue_by_city WHERE city = 'Pune';                    -- stored: stale

REFRESH MATERIALIZED VIEW revenue_by_city;
SELECT * FROM revenue_by_city WHERE city = 'Pune';
