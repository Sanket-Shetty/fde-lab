#!/usr/bin/env bash
# Build this commit, push it, and run it: bash cloud/deploy.sh
set -euo pipefail
TAG=${1:-$(git rev-parse --short HEAD)}
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
REPO=$(aws ecr describe-repositories --repository-names freshcart-app --query "repositories[0].repositoryUri" --output text)
SECRET=$(aws secretsmanager describe-secret --secret-id freshcart/api --query ARN --output text)

echo "1. image $TAG"
aws ecr get-login-password | docker login --username AWS --password-stdin "${REPO%%/*}" >/dev/null 2>&1
docker build --quiet -t "$REPO:$TAG" . >/dev/null
docker push --quiet "$REPO:$TAG" >/dev/null

echo "2. task definition"
FILE=$(mktemp) && trap 'rm -f "$FILE"' EXIT
sed "s|IMAGE|$REPO:$TAG|; s|\"VERSION\"|\"$TAG\"|; s|ACCOUNT|$ACCOUNT|; s|SECRET:|$SECRET:|" cloud/task.json >"$FILE"
TASK=$(aws ecs register-task-definition --cli-input-json "file://$FILE" --query taskDefinition.taskDefinitionArn --output text)

OLD=$(aws ecs describe-services --cluster freshcart --services api --query "services[0].taskDefinition" --output text)

echo "3. service ${TASK##*/}"
if [ "$(aws ecs describe-services --cluster freshcart --services api --query "services[0].status" --output text)" = ACTIVE ]; then
    aws ecs update-service --cluster freshcart --service api --task-definition "$TASK" >/dev/null
else
    SUBNETS=$(aws ec2 describe-subnets --filters Name=default-for-az,Values=true --query "join(',', Subnets[].SubnetId)" --output text)
    SG=$(aws ec2 describe-security-groups --filters Name=group-name,Values=fc-api --query "SecurityGroups[0].GroupId" --output text)
    TG=$(aws elbv2 describe-target-groups --names freshcart-api --query "TargetGroups[0].TargetGroupArn" --output text)
    aws ecs create-service --cluster freshcart --service-name api --task-definition "$TASK" --desired-count 1 \
        --launch-type FARGATE --health-check-grace-period-seconds 60 \
        --deployment-configuration "deploymentCircuitBreaker={enable=true,rollback=true}" \
        --network-configuration "awsvpcConfiguration={subnets=[$SUBNETS],securityGroups=[$SG],assignPublicIp=ENABLED}" \
        --load-balancers "targetGroupArn=$TG,containerName=api,containerPort=8000" >/dev/null
fi

echo "4. waiting until version $TAG answers"
URL=http://$(aws elbv2 describe-load-balancers --names freshcart --query "LoadBalancers[0].DNSName" --output text):8088
for _ in $(seq 30); do
    if curl -s -m 3 "$URL/health" | grep -q "\"version\":\"$TAG\""; then
        echo "done: $TAG is live at $URL"
        exit 0
    fi
    sleep 3
done
echo "FAILED: $TAG never became healthy. Its last words:"
aws logs tail /freshcart/api --since 3m --format short | grep -iE "error|exception" | tail -3 || true
if [ "$OLD" != None ]; then
    aws ecs update-service --cluster freshcart --service api --task-definition "$OLD" >/dev/null
    echo "rolled back to ${OLD##*/}"
fi
exit 1
