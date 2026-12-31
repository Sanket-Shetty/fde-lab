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

## Metrics API
Once: `psql -d freshcart_wh -f sql/wh/api.sql`, and the three `METRICS_` secrets in `.env` (`openssl rand -hex 32`).
Run: `uv run uvicorn fde_lab.metrics_api.main:app --reload`, then open http://localhost:8000/docs.
Reading needs `X-API-Key`. Reporting an issue needs a token from `POST /v1/token` (client credentials, 30 minutes).
Code: `src/fde_lab/metrics_api/` (routes in `main.py`, SQL in `warehouse.py`, fields in `schemas.py`, access in `auth.py`).

## Front ends
Start the metrics API first (see above).
- Dashboard for store managers: `uv run streamlit run ui/app.py`, then open http://localhost:8501.
- Small React page: `cd ui/web && npm install && npm run dev`, then open http://localhost:5173.
- Power BI: `docs/power-bi.md`.
