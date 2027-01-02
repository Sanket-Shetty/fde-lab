#!/usr/bin/env bash
# Delete everything of this chapter, most expensive first. Look at it before you run it.
set -uo pipefail # no -e: if one thing is already gone, go on
[[ "${AWS_ENDPOINT_URL:-}" == *localhost* || "${1:-}" == --real ]] || { echo "This is real AWS. Add --real if you mean it."; exit 1; }

aws ecs update-service --cluster freshcart --service api --desired-count 0 >/dev/null
aws ecs delete-service --cluster freshcart --service api --force >/dev/null
aws rds delete-db-instance --db-instance-identifier freshcart --skip-final-snapshot --delete-automated-backups >/dev/null
LB=$(aws elbv2 describe-load-balancers --names freshcart --query "LoadBalancers[0].LoadBalancerArn" --output text)
aws elbv2 delete-load-balancer --load-balancer-arn "$LB"
aws elbv2 wait load-balancers-deleted --load-balancer-arns "$LB"
aws elbv2 delete-target-group --target-group-arn "$(aws elbv2 describe-target-groups --names freshcart-api --query "TargetGroups[0].TargetGroupArn" --output text)"
aws rds wait db-instance-deleted --db-instance-identifier freshcart
aws ecs wait services-inactive --cluster freshcart --services api
aws ecs delete-cluster --cluster freshcart >/dev/null
aws ecr delete-repository --repository-name freshcart-app --force >/dev/null
aws secretsmanager delete-secret --secret-id freshcart/api --force-delete-without-recovery >/dev/null
aws logs delete-log-group --log-group-name /freshcart/api
for name in fc-db fc-api fc-alb; do # the group that others point to goes last
    aws ec2 delete-security-group --group-id "$(aws ec2 describe-security-groups --filters Name=group-name,Values=$name --query "SecurityGroups[0].GroupId" --output text)" >/dev/null
done
echo "still here: databases [$(aws rds describe-db-instances --query "DBInstances[].DBInstanceIdentifier" --output text)]" \
    "load balancers [$(aws elbv2 describe-load-balancers --query "LoadBalancers[].LoadBalancerName" --output text)]" \
    "clusters [$(aws ecs list-clusters --query clusterArns --output text)]"
