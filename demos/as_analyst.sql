-- run as: psql -U priya -d freshcart -f demos/as_analyst.sql
SELECT current_user;
SELECT * FROM analytics.revenue_by_city ORDER BY revenue DESC LIMIT 3;
SELECT email FROM app.customers LIMIT 1;
DROP VIEW analytics.orders_enriched;
CREATE TABLE analytics.my_table (id int);
