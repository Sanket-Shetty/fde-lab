#!/usr/bin/env bash
# Delete a test environment: bash cloud/destroy.sh staging
set -euo pipefail
ENV=${1:?which environment?}
[ "$ENV" != production ] || { echo "Not production. Nobody deletes that with a script."; exit 1; }
[[ "${AWS_ENDPOINT_URL:-}" == *localhost* || "${2:-}" == --real ]] ||
    { echo "This is real AWS. Add --real if you mean it."; exit 1; }

# Ask first, before anything is deleted.
read -rp "This deletes everything in $ENV. Type its name to go on: " ANSWER
[ "$ANSWER" = "$ENV" ] || { echo "Nothing was deleted."; exit 1; }

# The service came from deploy.sh, so Terraform doesn't know it.
aws ecs delete-service --cluster "freshcart-$ENV" --service api --force >/dev/null 2>&1 || true
terraform -chdir="infra/$ENV" destroy -auto-approve
