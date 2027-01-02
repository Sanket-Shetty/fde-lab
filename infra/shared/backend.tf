# Terraform's memory: in S3, with a lock, so two people can't change things at once.
terraform {
  backend "s3" {
    bucket       = "freshcart-tfstate-sanket"
    key          = "shared.tfstate"
    region       = "ap-south-1"
    use_lockfile = true
  }
}
