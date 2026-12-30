# Spark or DuckDB?

Measured on a MacBook M1 (8 cores, 8 GB), Spark 4.3.0 and DuckDB 2.0.1.
Data: 40 million orders, 7 Parquet files, about 0.6 GB (`demos/make_orders_huge.sql`).
Other programs were running, so look at the ratios, not the exact seconds.

| Store-day mart | Time | Result |
|---|---|---|
| Spark (`fde-spark-mart`) | 8.4 s | 1,825 rows |
| DuckDB (`demos/mart_duckdb.sql`) | 0.5 s | the same 1,825 rows |

| Inside Spark | Slow | Fast |
|---|---|---|
| Join with 500 stores | shuffle both: 24.7 s | broadcast: 4.0 s |
| Remove GST | Python UDF: 12.2 s | built-in: 1.7 s |
| Cores (same job) | 1 core: 8.3 s | 8 cores: 3.5 s |

**Decision for FreshCart:** stay on DuckDB, Postgres and dbt. We have 859 orders, not 40 million.
**Look again when** one job no longer fits on one big machine, or the customer already runs
Databricks, EMR or Glue. `store_day()` then runs there without changes; only `get_spark()` differs.
