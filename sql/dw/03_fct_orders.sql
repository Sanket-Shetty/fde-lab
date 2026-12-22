-- fct_orders. Grain: ONE ROW PER ORDER. Reloaded in full; safe to re-run.
-- Run: psql -d freshcart -f sql/dw/03_fct_orders.sql
CREATE TABLE IF NOT EXISTS dw.fct_orders (
    order_id          bigint PRIMARY KEY,  -- degenerate dimension (no table of its own)
    date_key          int NOT NULL REFERENCES dw.dim_date,
    customer_key      int NOT NULL REFERENCES dw.dim_customer,
    store_key         int NOT NULL REFERENCES dw.dim_store,
    status            text NOT NULL,
    amount            numeric(10, 2),      -- measure (NULL = unknown)
    delivered_revenue numeric(10, 2)       -- measure: amount if delivered, else 0
);

TRUNCATE dw.fct_orders;
INSERT INTO dw.fct_orders
SELECT o.order_id,
       to_char(o.order_date, 'YYYYMMDD')::int,
       c.customer_key,                     -- the customer version valid ON the order date
       s.store_key,
       o.status,
       o.amount,
       CASE WHEN o.status = 'delivered' THEN o.amount ELSE 0 END
FROM app.orders AS o
JOIN dw.dim_customer AS c
  ON c.customer_id = o.customer_id
 AND o.order_date >= c.valid_from AND o.order_date < c.valid_to
JOIN dw.dim_store AS s ON s.store_id = o.store_id;

SELECT count(*) AS fact_rows, sum(delivered_revenue) AS delivered_revenue FROM dw.fct_orders;
