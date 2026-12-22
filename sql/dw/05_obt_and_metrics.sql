-- One Big Table + shared metric definitions. Safe to re-run.
-- Run: psql -d freshcart -f sql/dw/05_obt_and_metrics.sql

-- One Big Table: the star, pre-joined into one wide view (easy for tools, no joins)
CREATE OR REPLACE VIEW dw.obt_orders AS
SELECT f.order_id, f.status, f.amount, f.delivered_revenue,
       d.full_date, d.day_name, d.is_weekend, d.month_name, d.year,
       c.customer_id, c.city AS customer_city_then, c.signup_date,
       s.store_id, s.city AS store_city, s.region
FROM dw.fct_orders AS f
JOIN dw.dim_date AS d USING (date_key)
JOIN dw.dim_customer AS c USING (customer_key)
JOIN dw.dim_store AS s USING (store_key);

-- Metrics defined ONCE, so every report agrees
CREATE OR REPLACE VIEW dw.metrics_store_day AS
SELECT d.full_date, s.store_id, s.region,
       count(*)                                           AS orders,
       count(*) FILTER (WHERE f.status = 'delivered')     AS delivered_orders,
       sum(f.delivered_revenue)                           AS revenue,
       round(sum(f.delivered_revenue)
             / nullif(count(f.amount) FILTER (WHERE f.status = 'delivered'), 0), 2)
                                                          AS avg_order_value,
       round(avg((f.status = 'cancelled')::int), 3)       AS cancel_rate
FROM dw.fct_orders AS f
JOIN dw.dim_date AS d USING (date_key)
JOIN dw.dim_store AS s USING (store_key)
GROUP BY d.full_date, s.store_id, s.region;
