resource "auth0_branding" "branding" {
  favicon_url = null
  logo_url    = var.env_name == "test" ? "https://ndla.no/static/logo.png" : null
  colors {
    page_background = "#000000"
    primary         = "#635dff"
  }
}

resource "auth0_custom_domain" "login_domain" {
  domain     = "login.${var.dns_root_domain}"
  type       = "auth0_managed_certs"
  tls_policy = "recommended"
}

data "aws_route53_zone" "env-ndla-no" {
  name = var.dns_root_domain
}

resource "aws_route53_record" "login_domain" {
  zone_id = data.aws_route53_zone.env-ndla-no.zone_id
  name    = auth0_custom_domain.login_domain.domain
  type    = "CNAME"
  ttl     = "300"
  records = [auth0_custom_domain.login_domain.verification[0].methods[0].record]
}

resource "auth0_custom_domain_verification" "login_domain_verification" {
  custom_domain_id = auth0_custom_domain.login_domain.id
  timeouts { create = "1m" }

  depends_on = [aws_route53_record.login_domain]
}
