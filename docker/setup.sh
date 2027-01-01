#!/usr/bin/env bash
# Fills the empty databases with all of November. Safe to run again: then it does nothing.
set -euo pipefail
export PGOPTIONS="--client-min-messages=warning"

# api.issues is the last thing we create, so if it exists, everything before it worked.
if [ "$(psql -d freshcart_wh -Atc "SELECT to_regclass('api.issues') IS NOT NULL")" = t ]; then
    echo "setup: the data is already here"
    exit 0
fi

app() { psql -d freshcart_dev -q -v ON_ERROR_STOP=1 -f "$1"; }
uv run fde-clean
app sql/schema.sql
uv run fde-load
for f in v2_updated_at day5 day6 history_nov day21_bad day21_fix month_end_nov; do
    app "tools/app/$f.sql"
done
psql -d freshcart_wh -q -v ON_ERROR_STOP=1 -f sql/wh/schema.sql
uv run fde-sync
uv run fde-copy-dims
(cd transform && uv run dbt snapshot --quiet && uv run dbt run --quiet --exclude tag:monthly)
psql -d freshcart_wh -q -v ON_ERROR_STOP=1 -f sql/wh/api.sql
echo "setup: ready, all of November is loaded"
