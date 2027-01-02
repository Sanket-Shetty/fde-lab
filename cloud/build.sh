#!/usr/bin/env bash
# Build the image of this commit, once. Staging and production then run the same image.
set -euo pipefail
TAG=${1:-$(git rev-parse --short HEAD)}
REPO=$(aws ecr describe-repositories --repository-names freshcart-app \
    --query "repositories[0].repositoryUri" --output text)

if aws ecr describe-images --repository-name freshcart-app --image-ids imageTag="$TAG" >/dev/null 2>&1; then
    echo "image $TAG is already in the registry"
    exit 0
fi
aws ecr get-login-password | docker login --username AWS --password-stdin "${REPO%%/*}" >/dev/null 2>&1
docker build --quiet -t "$REPO:$TAG" . >/dev/null
docker push --quiet "$REPO:$TAG" >/dev/null
echo "image $TAG built and pushed"
