resource "aws_route53_record" "www-env" {
  count   = local.create_dns_records ? 1 : 0
  zone_id = data.aws_route53_zone.env-ndla-no.zone_id
  name    = "www.${var.dns_root_domain}."
  type    = "CNAME"
  ttl     = "3600"
  records = ["${var.dns_root_domain}."]
}

resource "aws_route53_record" "friendly-tld-env" {
  count   = local.create_dns_records ? 1 : 0
  zone_id = data.aws_route53_zone.env-ndla-no.zone_id
  name    = var.env_name == "prod" ? "ndla.no" : ""
  type    = "A"

  alias {
    name                   = local.frontend_alias_target.name
    zone_id                = local.frontend_alias_target.zone_id
    evaluate_target_health = local.frontend_alias_target.evaluate_target_health
  }
}

resource "aws_route53_record" "learningpath-frontend-friendly-env" {
  count   = local.create_dns_records ? 1 : 0
  zone_id = data.aws_route53_zone.env-ndla-no.zone_id
  name    = "stier.${var.dns_root_domain}"
  type    = "A"

  alias {
    name                   = local.frontend_alias_target.name
    zone_id                = local.frontend_alias_target.zone_id
    evaluate_target_health = local.frontend_alias_target.evaluate_target_health
  }
}
