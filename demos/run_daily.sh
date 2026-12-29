#!/bin/sh
# The cron way: one script, run every morning.
# crontab line:  0 6 * * * cd ~/fde/fde-lab && sh demos/run_daily.sh >> data/cron.log 2>&1
uv run fde-sync
uv run fde-copy-dims
cd transform && uv run dbt build --quiet
echo "pipeline finished"
