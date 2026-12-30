# fde-lab

My Forward Deployed Engineer portfolio.

Chapter 1: terminal + CSV profiling.

## Monthly reconciliation with finance
Put the files in `data/finance/<month>/`, then: `psql -d freshcart_wh -f sql/wh/finance.sql`, `uv run fde-match`,
and in `transform/`: `uv run dbt build --select tag:monthly`. It fails until every difference has a decision.
Columns: `docs/finance-mapping.md`. November's result: `docs/data-issues-2026-11.md`.
