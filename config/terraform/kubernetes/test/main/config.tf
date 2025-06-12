terraform {
  required_version = "= 1.11.3"
  backend "s3" {
    bucket       = "terraform-state-files.ndla"
    key          = "kubernetes/test-environment.tfstate"
    region       = "eu-central-1"
    encrypt      = true
    use_lockfile = true
  }

  required_providers {
    auth0 = {
      source = "auth0/auth0"
    }
  }
}

