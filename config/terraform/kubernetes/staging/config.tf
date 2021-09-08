terraform {
  required_version = "= 0.13.7"
  backend "s3" {
    bucket  = "terraform-state-files.ndla"
    key     = "kubernetes/staging-terraform.tfstate"
    region  = "eu-central-1"
    encrypt = true
  }
}

