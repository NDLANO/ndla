data "terraform_remote_state" "environment" {
  backend = "s3"

  config = {
    bucket  = "terraform-state-files.ndla"
    key     = "kubernetes/${env}-terraform.tfstate"
    region  = "eu-central-1"
  }
}