terraform {
  required_version = "= 1.13.4"
  backend "s3" {
    bucket              = "terraform-state-files.ndla"
    key                 = "kubernetes/staging-environment.tfstate"
    region              = "eu-central-1"
    encrypt             = true
    use_lockfile        = true
    allowed_account_ids = ["360689109834"]
  }
}
