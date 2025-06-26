resource "auth0_connection" "facebook" {
  name     = "facebook"
  realms   = ["facebook"]
  strategy = "facebook"
  options {
    scopes = ["email"]
  }
}

resource "auth0_connection" "google_oauth2" {
  name     = "google-oauth2"
  realms   = ["google-oauth2"]
  strategy = "google-oauth2"
  options {
    client_id     = local.google_client_id
    client_secret = local.google_client_secret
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
