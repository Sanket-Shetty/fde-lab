#!/bin/sh
# Chapter 16 starting point: orders for 1-20 Nov, loaded and modelled. Safe to re-run.
# Resets freshcart_dev and freshcart_wh (practice databases). Never touches freshcart.
set -e  # stop at the first error
export PGOPTIONS="--client-min-messages=warning"
app() { psql -d freshcart_dev -q -f "$1"; }
app sql/schema.sql && uv run fde-load
app tools/app/v2_updated_at.sql && app tools/app/day5.sql
dropdb --if-exists freshcart_wh && createdb freshcart_wh
psql -d freshcart_wh -q -f sql/wh/schema.sql
uv run fde-sync
app tools/app/day6.sql && app tools/app/history_nov.sql
uv run fde-sync && uv run fde-copy-dims
cd transform && uv run dbt snapshot --quiet && uv run dbt run --quiet
echo "ready: orders up to 20 Nov"
