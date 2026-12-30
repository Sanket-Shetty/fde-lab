-- Spark's mart against dbt's mart: rows that are in only one of them.
SELECT 'only in spark' AS which, count(*) AS n FROM
    (FROM 'data/spark/mart/*.parquet' EXCEPT FROM 'data/spark/dbt_mart.parquet')
UNION ALL
SELECT 'only in dbt', count(*) FROM
    (FROM 'data/spark/dbt_mart.parquet' EXCEPT FROM 'data/spark/mart/*.parquet');

SELECT count(*) AS mart_rows, sum(revenue_inr) AS november
FROM 'data/spark/mart/*.parquet' WHERE order_date BETWEEN '2026-11-01' AND '2026-11-30';
