data "onepassword_item" "auth0-credentials" {
  vault = data.onepassword_vault.ndla-vault.uuid
  title = "Auth0 Management Client - ${var.env_name}"
}

provider "auth0" {
  debug         = true
  domain        = var.auth0_domain
  client_id     = data.onepassword_item.auth0-credentials.username
  client_secret = data.onepassword_item.auth0-credentials.credential
}

provider "onepassword" {

}

provider "aws" {
  region              = var.aws_region
  allowed_account_ids = [var.account_id]
  default_tags {
    tags = {
      Environment = var.env_name
      Terraform   = "true"
    }
  }
}
