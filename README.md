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

## Everything in Docker
Needs Docker Desktop, the raw files in `data/freshcart_raw`, and a filled `.env` (see `.env.example`).

    docker compose up -d         # start; the first time takes several minutes
    docker compose ps -a         # setup should say Exited (0), the others Up
    docker compose logs -f api   # follow the log of one service
    docker compose down          # stop; the data stays
    docker compose down -v       # stop and DELETE the database

| What | Address |
|---|---|
| Dashboard | http://localhost:8502 |
| React page | http://localhost:5174 |
| Metrics API | http://localhost:8001/docs |
| Airflow (user `admin`) | http://localhost:8081 |
| Postgres | localhost:5433, user `postgres` |

Airflow's password: `docker compose exec airflow cat /opt/airflow/simple_auth_manager_passwords.json.generated`

This setup is for one laptop: the pipeline uses the database superuser, and nothing has HTTPS.

## AWS (practiced with Floci)
Floci is a free AWS emulator in Docker. In every new terminal tab: `source cloud/env.sh`.

    docker compose -f cloud/floci.yaml up -d --wait   # start the practice AWS
    bash cloud/bootstrap.sh                           # the bucket for Terraform's state
    terraform -chdir=infra/shared init                # the same for staging and production
    terraform -chdir=infra/shared apply               # read the plan before you type yes
    bash cloud/load-db.sh staging                     # copy the warehouse into RDS
    bash cloud/secret.sh staging                      # secrets from .env into Secrets Manager
    bash cloud/build.sh                               # image of this commit, built once
    bash cloud/deploy.sh staging                      # run it (add an older commit to go back)
    bash cloud/smoke.sh staging                       # is November still right?
    bash cloud/destroy.sh staging                     # delete the test environment

## CI/CD
- `ci.yml`: every pull request. Lint, types, tests, a full dbt build on sample data, Terraform checks.
- `deploy.yml`: a merge to `main` goes to staging. Production: Actions, deploy, "Run workflow".
