#!/usr/bin/env bash
# Put the API's secrets from .env into Secrets Manager: bash cloud/secret.sh staging
set -euo pipefail
ENV=${1:?staging or production}
source .env
HOST=$(aws rds describe-db-instances --db-instance-identifier "freshcart-$ENV" \
    --query "DBInstances[0].join(':', [Endpoint.Address, to_string(Endpoint.Port)])" --output text)
FILE=$(mktemp) && trap 'rm -f "$FILE"' EXIT # a file, so the values never show up in `ps` or history

jq -n --arg db "postgresql://fc_api:$RDS_API_PASSWORD@$HOST/freshcart_wh" --arg key "$METRICS_API_KEY" \
    --arg client "$METRICS_CLIENT_SECRET" --arg jwt "$METRICS_JWT_SECRET" \
    '{METRICS_DATABASE_URL: $db, METRICS_API_KEY: $key, METRICS_CLIENT_SECRET: $client, METRICS_JWT_SECRET: $jwt}' >"$FILE"

aws secretsmanager put-secret-value --secret-id "freshcart-$ENV/api" --secret-string "file://$FILE" --query Name --output text
