resource "auth0_branding" "branding" {
  favicon_url = null
  logo_url    = var.env_name == "test" ? "https://ndla.no/static/logo.png" : null
  colors {
    page_background = "#000000"
    primary         = "#635dff"
  }
}

resource "auth0_custom_domain" "login_domain" {
  domain     = replace("login.${var.env_name}.ndla.no", "prod.", "")
  type       = "auth0_managed_certs"
  tls_policy = "recommended"
}

resource "auth0_custom_domain_verification" "login_domain_verification" {
  custom_domain_id = auth0_custom_domain.login_domain.id
  timeouts { create = "15m" }
}
