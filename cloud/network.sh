#!/usr/bin/env bash
# Three doors in a row: internet -> load balancer -> API -> database. Run once.
set -euo pipefail
VPC=$(aws ec2 describe-vpcs --filters Name=is-default,Values=true --query "Vpcs[0].VpcId" --output text)

group() { # name, description
    aws ec2 create-security-group --group-name "$1" --description "$2" --vpc-id "$VPC" --query GroupId --output text
}
ALB=$(group fc-alb "Load balancer: open to the internet")
API=$(group fc-api "API: only from the load balancer")
DB=$(group fc-db "Database: only from the API")

aws ec2 authorize-security-group-ingress --group-id "$ALB" --protocol tcp --port 8088 --cidr 0.0.0.0/0 >/dev/null
aws ec2 authorize-security-group-ingress --group-id "$API" --protocol tcp --port 8000 --source-group "$ALB" >/dev/null
aws ec2 authorize-security-group-ingress --group-id "$DB" --protocol tcp --port 5432 --source-group "$API" >/dev/null
echo "load balancer $ALB  api $API  database $DB"
