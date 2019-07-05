terraform {
  required_version = "= 0.11.14"
  backend "s3" {
    bucket = "terraform-state-files.ndla"
    key = "kubernetes/test-terraform.tfstate"
    region = "eu-central-1"
    encrypt = true
  }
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
