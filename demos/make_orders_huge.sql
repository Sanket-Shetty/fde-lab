-- A pretend future: FreshCart with 500 stores and 40 million orders a year.
-- hash() instead of random(), so everybody gets the same numbers.
.timer on
COPY (
    SELECT
        i AS order_id,
        DATE '2026-01-01' + CAST(hash(i) % 365 AS INTEGER) AS order_date,
        'FC-' || lpad(CAST(1 + hash(i, 's') % 500 AS VARCHAR), 3, '0') AS store_id,
        CASE WHEN hash(i, 'g') % 10 < 3 THEN 'GUEST'  -- 30% order without an account
             ELSE 'C' || lpad(CAST(hash(i, 'c') % 1000000 AS VARCHAR), 6, '0') END AS customer_id,
        CASE WHEN hash(i, 't') % 100 < 86 THEN 'delivered'
             WHEN hash(i, 't') % 100 < 94 THEN 'cancelled'
             WHEN hash(i, 't') % 100 < 98 THEN 'returned' ELSE 'pending' END AS order_status,
        CAST(50 + (hash(i, 'a') % 145000) / 100 AS DECIMAL(10, 2)) AS amount_inr
    FROM range(1, 40000001) AS t(i)
) TO 'data/huge/orders' (FORMAT parquet, FILE_SIZE_BYTES '100MB', OVERWRITE);

COPY (
    SELECT 'FC-' || lpad(CAST(i AS VARCHAR), 3, '0') AS store_id,
           ['Mumbai', 'Pune', 'Bengaluru', 'Delhi', 'Hyderabad'][1 + i % 5] AS store_city
    FROM range(1, 501) AS t(i)
) TO 'data/huge/stores.parquet' (FORMAT parquet);
