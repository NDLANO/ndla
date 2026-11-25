data "onepassword_vault" "ndla-vault" {
  name = "320-NDLA"
}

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
