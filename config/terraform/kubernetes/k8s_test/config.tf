terraform {
  required_version = "= 0.11.10"
  backend "s3" {
    bucket = "terraform-state-files.ndla"
    key = "kubernetes/k8s_test-terraform.tfstate"
    region = "eu-central-1"
    encrypt = true
  }
}

locals {
  env_name = "k8s_test"
  aws_region = "eu-west-1"
}

data "terraform_remote_state" "tfstate_files" {
  backend = "s3"
  config {
    bucket = "terraform-state-files.ndla"
    key = "kubernetes/${local.env_name}-terraform.tfstate"
    region = "eu-central-1"
    encrypt = true
  }
}

