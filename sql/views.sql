-- Analytics layer: what analysts and Power BI read. Safe to re-run.
-- Run: psql -d freshcart -f sql/views.sql
DROP SCHEMA IF EXISTS analytics CASCADE;
CREATE SCHEMA analytics;

-- A view is a saved query: always up to date, computed every time you read it.
CREATE VIEW analytics.orders_enriched AS
SELECT o.order_id, o.order_date, o.status, o.amount,
       o.customer_id, c.city AS customer_city,
       o.store_id, s.city AS store_city
FROM app.orders AS o
JOIN app.customers AS c USING (customer_id)
JOIN app.stores AS s USING (store_id);

-- A materialised view stores its result: fast to read, but only as fresh as
-- its last REFRESH.
CREATE MATERIALIZED VIEW analytics.revenue_by_city AS
SELECT store_city AS city, count(*) AS orders, sum(amount) AS revenue
FROM analytics.orders_enriched
WHERE status = 'delivered'
GROUP BY store_city;
