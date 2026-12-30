-- The same mart on 40 million orders, in DuckDB.
.timer on
COPY (
    SELECT order_date, coalesce(store_city, 'Unknown') AS store_city, count(*) AS orders,
           count(*) FILTER (order_status = 'delivered') AS delivered_orders,
           count(*) FILTER (order_status = 'pending') AS pending_orders,
           count(*) FILTER (order_status = 'cancelled') AS cancelled_orders,
           count(*) FILTER (order_status = 'returned') AS returned_orders,
           coalesce(sum(amount_inr) FILTER (order_status = 'delivered'), 0)::DECIMAL(12, 2) AS revenue_inr
    FROM 'data/huge/orders/*.parquet' LEFT JOIN 'data/huge/stores.parquet' USING (store_id)
    GROUP BY ALL
) TO 'data/huge/mart_duckdb.parquet';
