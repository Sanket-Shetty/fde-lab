# Staging: like production, but small, and we may break it.
terraform {
  required_version = ">= 1.11"
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 6.75" }
  }
  backend "s3" {
    bucket       = "freshcart-tfstate-sanket"
    key          = "staging.tfstate"
    region       = "ap-south-1"
    use_lockfile = true
  }
}

provider "aws" {
  region = "ap-south-1"
  default_tags {
    tags = { project = "freshcart", env = "staging", managed_by = "terraform" }
  }
}

variable "db_admin_password" { # comes from TF_VAR_db_admin_password
  type      = string
  sensitive = true
  ephemeral = true
}

module "freshcart" {
  source            = "../modules/freshcart"
  env               = "staging"
  port              = 8088
  db_admin_password = var.db_admin_password
}

output "url" {
  value = module.freshcart.url
}
