terraform {
  required_version = "= 1.3.2"
  backend "s3" {
    bucket  = "terraform-state-files.ndla"
    key     = "kubernetes/test-environment.tfstate"
    region  = "eu-central-1"
    encrypt = true
  }
}

