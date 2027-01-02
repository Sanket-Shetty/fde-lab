#!/usr/bin/env bash
# The one thing Terraform can't make for itself: the bucket for its own memory. Run once.
set -euo pipefail
BUCKET=freshcart-tfstate-sanket
aws s3api head-bucket --bucket $BUCKET >/dev/null 2>&1 || aws s3 mb s3://$BUCKET
aws s3api put-bucket-versioning --bucket $BUCKET --versioning-configuration Status=Enabled
echo "state bucket ready: $BUCKET"
