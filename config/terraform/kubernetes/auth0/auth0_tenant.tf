resource "auth0_tenant" "tenant" {
  allowed_logout_urls = var.env_name == "prod" ? ["https://edndla.zendesk.com/"] : []
  enabled_locales     = var.env_name == "test" ? ["en", "nb", "nn"] : ["en"]
  friendly_name       = var.env_name == "test" ? "NDLA" : null
  picture_url         = var.env_name == "test" ? "https://ndla.no/static/logo.png" : null
  flags {
    allow_legacy_delegation_grant_types = true
    allow_legacy_ro_grant_types         = true
    allow_legacy_tokeninfo_endpoint     = true
    enable_idtoken_api2                 = true
    enable_legacy_profile               = true
  }
}

resource "auth0_custom_domain" "login_domain" {
  domain     = replace("login.${var.env_name}.ndla.no", "prod.", "")
  type       = "auth0_managed_certs"
  tls_policy = "recommended"
}

resource "auth0_custom_domain_verification" "login_domain_verification" {
  depends_on        = [aws_route53_record.login_domain]
  custom_domain_id  = auth0_custom_domain.login_domain.id
  timeouts { create = "15m" }
}

resource "aws_route53_record" "login_domain" {
  zone_id = data.terraform_remote_state.environment.outputs.route53_env_zone_id
  name    = "login"
  type    = "CNAME"
  ttl     = "300"
  records = [auth0_custom_domain.login_domain.verification[0].methods[0].record]
}
