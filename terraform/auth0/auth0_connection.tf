resource "auth0_connection" "facebook" {
  name     = "facebook"
  strategy = "facebook"
  options {
    scopes = ["email"]
  }
}

data "onepassword_vault" "ndla-vault" {
  name = "320-NDLA"
}

data "onepassword_item" "google-oauth2-credentials" {
  vault = data.onepassword_vault.ndla-vault.uuid
  title = "GOOGLE_CLIENT_AUTH0"
}

resource "auth0_connection" "google_oauth2" {
  name     = "google-oauth2"
  realms   = ["google-oauth2"]
  strategy = "google-oauth2"
  options {
    client_id     = data.onepassword_item.google-oauth2-credentials.username
    client_secret = data.onepassword_item.google-oauth2-credentials.credential
    scopes        = ["email", "profile"]
  }
}

resource "auth0_connection" "username_password_authentication" {
  name     = "Username-Password-Authentication"
  realms   = ["Username-Password-Authentication"]
  strategy = "auth0"
  options {
    disable_signup         = true
    password_policy        = "good"
    brute_force_protection = true
    mfa {
      active                 = true
      return_enroll_settings = true
    }
    password_complexity_options {
      min_length = 8
    }
  }
}
