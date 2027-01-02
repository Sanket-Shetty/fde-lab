#!/usr/bin/env bash
# What the API needs around it: a role, a cluster, a log group and a load balancer. Run once.
set -euo pipefail
ROLE=freshcart-api-execution
aws iam create-role --role-name $ROLE --assume-role-policy-document file://cloud/iam/ecs-trust.json >/dev/null
aws iam attach-role-policy --role-name $ROLE \
    --policy-arn arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy
aws iam put-role-policy --role-name $ROLE --policy-name read-secret --policy-document file://cloud/iam/read-secret.json

aws ecs create-cluster --cluster-name freshcart >/dev/null
aws logs create-log-group --log-group-name /freshcart/api
aws logs put-retention-policy --log-group-name /freshcart/api --retention-in-days 14

VPC=$(aws ec2 describe-vpcs --filters Name=is-default,Values=true --query "Vpcs[0].VpcId" --output text)
SUBNETS=$(aws ec2 describe-subnets --filters Name=vpc-id,Values="$VPC" --query "Subnets[].SubnetId" --output text)
SG=$(aws ec2 describe-security-groups --filters Name=group-name,Values=fc-alb --query "SecurityGroups[0].GroupId" --output text)

LB=$(aws elbv2 create-load-balancer --name freshcart --subnets $SUBNETS --security-groups "$SG" \
    --query "LoadBalancers[0].LoadBalancerArn" --output text)
TG=$(aws elbv2 create-target-group --name freshcart-api --protocol HTTP --port 8000 --vpc-id "$VPC" --target-type ip \
    --health-check-path /health --health-check-interval-seconds 10 --healthy-threshold-count 2 \
    --query "TargetGroups[0].TargetGroupArn" --output text)
aws elbv2 modify-target-group-attributes --target-group-arn "$TG" \
    --attributes Key=deregistration_delay.timeout_seconds,Value=10 >/dev/null # old containers leave quickly
aws elbv2 create-listener --load-balancer-arn "$LB" --protocol HTTP --port 8088 \
    --default-actions Type=forward,TargetGroupArn="$TG" >/dev/null
echo "address: http://$(aws elbv2 describe-load-balancers --names freshcart --query "LoadBalancers[0].DNSName" --output text):8088"
