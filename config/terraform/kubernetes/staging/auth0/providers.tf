data "onepassword_vault" "ndla-vault" {
  name = "320-NDLA"
}

data "onepassword_item" "auth0-credentials" {
  vault = data.onepassword_vault.ndla-vault.uuid
  title = "Auth0 Management Client - staging"
}

provider "auth0" {
  debug         = true
  domain        = "ndla-staging.eu.auth0.com"
  client_id     = data.onepassword_item.auth0-credentials.username
  client_secret = data.onepassword_item.auth0-credentials.credential
}

provider "onepassword" {
  account = "knowit.1password.eu"
}
