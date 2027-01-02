#!/usr/bin/env bash
# Copy the warehouse from Postgres into RDS, and create the API's user: bash cloud/load-db.sh staging
set -euo pipefail
ENV=${1:?staging or production}
source .env
read -r HOST PORT < <(aws rds describe-db-instances --db-instance-identifier "freshcart-$ENV" \
    --query "DBInstances[0].Endpoint.[Address,Port]" --output text)

# Only the tables that the API reads. Views need more tables, and nobody asks for them here.
pg_dump -d freshcart_wh -t 'analytics.dim_*' -t 'analytics.fct_*' -t 'analytics.mart_*' \
    --no-owner --no-privileges --clean --if-exists -f data/warehouse.sql

export PGHOST=$HOST PGPORT=$PORT PGUSER=fcadmin PGPASSWORD=$RDS_ADMIN_PASSWORD PGDATABASE=freshcart_wh
export PGOPTIONS="--client-min-messages=warning" RDS_API_PASSWORD
psql -q -c "CREATE SCHEMA IF NOT EXISTS analytics"
psql -q -v ON_ERROR_STOP=1 -f data/warehouse.sql >/dev/null
psql -q -v ON_ERROR_STOP=1 -f sql/wh/api.sql
psql -q -v ON_ERROR_STOP=1 <<'SQL'
\getenv pw RDS_API_PASSWORD
ALTER ROLE fc_api PASSWORD :'pw';
SQL
echo "orders in $ENV: $(psql -Atc 'SELECT count(*) FROM analytics.fct_orders')"
