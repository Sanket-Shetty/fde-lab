# What all environments share: one registry for the images, one bucket for the raw files.
terraform {
  required_version = ">= 1.11"
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 6.75" }
  }
}

provider "aws" {
  region = "ap-south-1"
}

resource "aws_ecr_repository" "app" {
  name                 = "freshcart-app"
  image_tag_mutability = "IMMUTABLE"
}

resource "aws_s3_bucket" "raw" {
  bucket = "freshcart-raw-sanket"
}

resource "aws_s3_bucket_versioning" "raw" {
  bucket = aws_s3_bucket.raw.id
  versioning_configuration {
    status = "Enabled"
  }
}
