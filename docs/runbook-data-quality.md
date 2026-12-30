# Runbook: the quality gate failed

The gate runs before dbt, so the dashboard still shows the last good day.
Old but right. Don't skip the gate to "get the numbers out".

1. **Look.** Read the alert, then the rows:
   `psql -d freshcart_wh -c "SELECT * FROM stg.orders WHERE order_date = '<day>' LIMIT 20"`
2. **Decide: is it us or the source?** `uv run python demos/reconcile.py`
   Source and warehouse agree: the source is wrong. They differ: our sync is.
3. **Tell people.** Who uses it: `uv run dbt ls --select source:app.orders+ --resource-type exposure`
   (from `transform/`). Say what is wrong, since when, and when you'll write again.
4. **Fix at the source.** The owner is in `contracts/app_orders.yml`. Don't patch `stg` by hand.
5. **Reload.** Corrected rows have a new `updated_at`, so run a normal `uv run fde-sync`,
   not the old day's window.
6. **Check, then restart.** `uv run fde-quality day <day>`, then
   `airflow tasks clear freshcart_daily --only-failed --start-date <day> --end-date <next day>`
7. **Learn.** Which check would have caught it earlier? Add it.

## Incidents
| Day | What | Caught by | Fix |
|---|---|---|---|
| 2026-11-21 | Amounts in paise; FC-03 offline | quality gate | 24 rows corrected, 7 late orders |
