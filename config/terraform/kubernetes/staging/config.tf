terraform {
  required_version = "= 0.12.17"
  backend "s3" {
    bucket  = "terraform-state-files.ndla"
    key     = "kubernetes/staging-terraform.tfstate"
    region  = "eu-central-1"
    encrypt = true
  }
}

