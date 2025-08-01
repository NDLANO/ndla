data "terraform_remote_state" "staging" {
  backend = "s3"

  config = {
    bucket = "terraform-state-files.ndla"
    key    = "kubernetes/staging-environment.tfstate"
    region = "eu-central-1"
  }
}

data "terraform_remote_state" "test" {
  backend = "s3"

  config = {
    bucket = "terraform-state-files.ndla"
    key    = "kubernetes/test-environment.tfstate"
    region = "eu-central-1"
  }
}
