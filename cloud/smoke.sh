#!/usr/bin/env bash
# Is it really working? Ask the running API for a number that we know: bash cloud/smoke.sh staging
set -euo pipefail
ENV=${1:?staging or production}
source .env
URL=$(terraform -chdir="infra/$ENV" output -raw url)
NOVEMBER="$URL/v1/revenue?start=2026-11-01&end=2026-11-30"

TOTAL=$(curl -sf -H "X-API-Key: $METRICS_API_KEY" "$NOVEMBER" | jq -r .total_inr)
[ "$TOTAL" = 596401.36 ] || { echo "WRONG: November is $TOTAL"; exit 1; }
STATUS=$(curl -s -o /dev/null -w '%{http_code}' "$NOVEMBER")
[ "$STATUS" = 401 ] || { echo "WRONG: without a key we got $STATUS"; exit 1; }
echo "$ENV is fine: November = $TOTAL, no key = $STATUS"
