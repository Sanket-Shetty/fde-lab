\timing on
CREATE INDEX orders_big_customer_idx ON app.orders_big (customer_id);
SELECT pg_size_pretty(pg_relation_size('app.orders_big')) AS table_size,
       pg_size_pretty(pg_relation_size('app.orders_big_customer_idx')) AS index_size;
