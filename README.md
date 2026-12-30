# fde-lab

My Forward Deployed Engineer portfolio.

Chapter 1: terminal + CSV profiling.

## Monthly reconciliation with finance
Put the files in `data/finance/<month>/`, then: `psql -d freshcart_wh -f sql/wh/finance.sql`, `uv run fde-match`,
and in `transform/`: `uv run dbt build --select tag:monthly`. It fails until every difference has a decision.
Columns: `docs/finance-mapping.md`. November's result: `docs/data-issues-2026-11.md`.

## Spark
Needs Java 21 and `JAVA_HOME` in `.env`. Files for Spark: `duckdb < sql/lake/export_for_spark.sql`, then
`uv run fde-spark-mart data/spark/orders.parquet data/spark/stores.parquet data/spark/mart`.
When to use it, with timings: `docs/spark-vs-duckdb.md`.
