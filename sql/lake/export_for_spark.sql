-- Orders, stores and the dbt mart from the warehouse, as Parquet files for Spark (chapter 18).
-- Run from the repo root: duckdb < sql/lake/export_for_spark.sql
INSTALL postgres;
LOAD postgres;
ATTACH 'dbname=freshcart_wh' AS wh (TYPE postgres, READ_ONLY);

COPY (SELECT order_id, order_date, store_id, customer_id, status AS order_status, amount AS amount_inr
      FROM wh.stg.orders) TO 'data/spark/orders.parquet';
COPY (SELECT store_id, city AS store_city FROM wh.stg.stores) TO 'data/spark/stores.parquet';
COPY (SELECT * FROM wh.analytics.mart_store_day) TO 'data/spark/dbt_mart.parquet';
