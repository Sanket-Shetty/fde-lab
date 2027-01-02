resource "aws_db_instance" "warehouse" {
  identifier        = local.name
  engine            = "postgres"
  engine_version    = "16"
  instance_class    = "db.t4g.micro"
  allocated_storage = 20
  storage_encrypted = true
  db_name           = "freshcart_wh"

  username            = "fcadmin"
  password_wo         = var.db_admin_password # wo = write only: not in the state
  password_wo_version = 1                     # new password? count up

  publicly_accessible    = false
  vpc_security_group_ids = [aws_security_group.door["db"].id]

  backup_retention_period   = var.backup_days
  deletion_protection       = var.protect
  skip_final_snapshot       = !var.protect
  final_snapshot_identifier = var.protect ? "${local.name}-last" : null
}

# Only the empty box. cloud/secret.sh puts the values in, so they never pass through Terraform.
resource "aws_secretsmanager_secret" "api" {
  name                    = "${local.name}/api"
  recovery_window_in_days = var.protect ? 7 : 0
}
