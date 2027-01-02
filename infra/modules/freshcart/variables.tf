variable "env" {
  description = "staging or production"
  type        = string
}

variable "port" {
  description = "Port of the load balancer"
  type        = number
}

variable "backup_days" {
  type    = number
  default = 1
}

variable "protect" {
  description = "true: the database can't be deleted by accident"
  type        = bool
  default     = false
}

variable "db_admin_password" {
  type      = string
  sensitive = true # never printed
  ephemeral = true # never written to the state
}

locals {
  name = "freshcart-${var.env}"
}
