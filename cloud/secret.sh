#!/usr/bin/env bash
# Put the API's secrets from .env into Secrets Manager. Safe to run again: then it updates them.
set -euo pipefail
source .env
HOST=$(aws rds describe-db-instances --db-instance-identifier freshcart \
    --query "DBInstances[0].join(':', [Endpoint.Address, to_string(Endpoint.Port)])" --output text)
FILE=$(mktemp) && trap 'rm -f "$FILE"' EXIT # a file, so the values never show up in `ps` or history

jq -n --arg db "postgresql://fc_api:$RDS_API_PASSWORD@$HOST/freshcart_wh" --arg key "$METRICS_API_KEY" \
    --arg client "$METRICS_CLIENT_SECRET" --arg jwt "$METRICS_JWT_SECRET" \
    '{METRICS_DATABASE_URL: $db, METRICS_API_KEY: $key, METRICS_CLIENT_SECRET: $client, METRICS_JWT_SECRET: $jwt}' >"$FILE"

aws secretsmanager create-secret --name freshcart/api --secret-string "file://$FILE" --query ARN --output text 2>/dev/null ||
    aws secretsmanager put-secret-value --secret-id freshcart/api --secret-string "file://$FILE" --query ARN --output text
