#!/usr/bin/env bash
# Run an image in an environment: bash cloud/deploy.sh staging [commit]
set -euo pipefail
ENV=${1:?staging or production}
TAG=${2:-$(git rev-parse --short HEAD)}
NAME=freshcart-$ENV
URL=$(terraform -chdir="infra/$ENV" output -raw url)
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
REPO=$(aws ecr describe-repositories --repository-names freshcart-app \
    --query "repositories[0].repositoryUri" --output text)
SECRET=$(aws secretsmanager describe-secret --secret-id "$NAME/api" --query ARN --output text)
service() { aws ecs describe-services --cluster "$NAME" --services api --query "services[0].$1" --output text; }

echo "1. task definition for $TAG"
FILE=$(mktemp) && trap 'rm -f "$FILE"' EXIT
sed "s|freshcart-ENV|$NAME|; s|IMAGE|$REPO:$TAG|; s|\"VERSION\"|\"$TAG\"|; s|ACCOUNT|$ACCOUNT|; s|SECRET:|$SECRET:|" \
    cloud/task.json >"$FILE"
TASK=$(aws ecs register-task-definition --cli-input-json "file://$FILE" \
    --query taskDefinition.taskDefinitionArn --output text)
OLD=$(service taskDefinition)

echo "2. service in $ENV"
if [ "$(service status)" = ACTIVE ]; then
    aws ecs update-service --cluster "$NAME" --service api --task-definition "$TASK" >/dev/null
else
    SUBNETS=$(aws ec2 describe-subnets --filters Name=default-for-az,Values=true \
        --query "join(',', Subnets[].SubnetId)" --output text)
    SG=$(aws ec2 describe-security-groups --filters Name=group-name,Values="$NAME-api" \
        --query "SecurityGroups[0].GroupId" --output text)
    TG=$(aws elbv2 describe-target-groups --names "$NAME-api" --query "TargetGroups[0].TargetGroupArn" --output text)
    aws ecs create-service --cluster "$NAME" --service-name api --task-definition "$TASK" --desired-count 1 \
        --launch-type FARGATE --health-check-grace-period-seconds 60 \
        --deployment-configuration "deploymentCircuitBreaker={enable=true,rollback=true}" \
        --network-configuration "awsvpcConfiguration={subnets=[$SUBNETS],securityGroups=[$SG],assignPublicIp=ENABLED}" \
        --load-balancers "targetGroupArn=$TG,containerName=api,containerPort=8000" >/dev/null
fi

echo "3. waiting until $TAG answers"
for _ in $(seq 40); do
    if curl -s -m 3 "$URL/health" | grep -q "\"version\":\"$TAG\""; then
        echo "done: $TAG is live in $ENV"
        exit 0
    fi
    sleep 3
done
echo "FAILED: $TAG never became healthy. Its last words:"
aws logs tail "/$NAME/api" --since 3m --format short | grep -iE "error|exception" | tail -3 || true
if [ "$OLD" != None ]; then
    aws ecs update-service --cluster "$NAME" --service api --task-definition "$OLD" >/dev/null
    echo "rolled back to ${OLD##*/}"
fi
exit 1
