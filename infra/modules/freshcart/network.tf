# Three doors in a row: internet -> load balancer -> API -> database.
data "aws_vpc" "default" {
  default = true
}

data "aws_subnets" "default" {
  filter {
    name   = "vpc-id"
    values = [data.aws_vpc.default.id]
  }
}

resource "aws_security_group" "door" {
  for_each    = toset(["alb", "api", "db"])
  name        = "${local.name}-${each.key}"
  description = "FreshCart ${var.env}: ${each.key}"
  vpc_id      = data.aws_vpc.default.id
}

resource "aws_vpc_security_group_ingress_rule" "internet_to_alb" {
  security_group_id = aws_security_group.door["alb"].id
  cidr_ipv4         = "0.0.0.0/0"
  ip_protocol       = "tcp"
  from_port         = var.port
  to_port           = var.port
}

resource "aws_vpc_security_group_ingress_rule" "alb_to_api" {
  security_group_id            = aws_security_group.door["api"].id
  referenced_security_group_id = aws_security_group.door["alb"].id
  ip_protocol                  = "tcp"
  from_port                    = 8000
  to_port                      = 8000
}

resource "aws_vpc_security_group_ingress_rule" "api_to_db" {
  security_group_id            = aws_security_group.door["db"].id
  referenced_security_group_id = aws_security_group.door["api"].id
  ip_protocol                  = "tcp"
  from_port                    = 5432
  to_port                      = 5432
}

# Terraform removes AWS's "everything may go out" rule, so we write it down.
resource "aws_vpc_security_group_egress_rule" "out" {
  for_each          = aws_security_group.door
  security_group_id = each.value.id
  cidr_ipv4         = "0.0.0.0/0"
  ip_protocol       = "-1"
}
