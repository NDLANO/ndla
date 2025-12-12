resource "aws_route53_record" "www-env" {
  count   = local.create_dns_records && var.env_name != "prod" ? 1 : 0
  zone_id = aws_route53_zone.env-ndla-no[count.index].id
  name    = "www"
  type    = "A"

  alias {
    name                   = local.frontend_alias_target.name
    zone_id                = local.frontend_alias_target.zone_id
    evaluate_target_health = local.frontend_alias_target.evaluate_target_health
  }
}

resource "aws_route53_record" "friendly-tld-env" {
  count   = local.create_dns_records && var.env_name != "prod" ? 1 : 0
  zone_id = aws_route53_zone.env-ndla-no[count.index].zone_id
  name    = ""
  type    = "A"

  alias {
    name                   = local.frontend_alias_target.name
    zone_id                = local.frontend_alias_target.zone_id
    evaluate_target_health = local.frontend_alias_target.evaluate_target_health
  }
}

resource "aws_route53_record" "learningpath-frontend-friendly-env" {
  count   = local.create_dns_records && var.env_name != "prod" ? 1 : 0
  zone_id = aws_route53_zone.env-ndla-no[count.index].id
  name    = "stier"
  type    = "A"

  alias {
    name                   = local.frontend_alias_target.name
    zone_id                = local.frontend_alias_target.zone_id
    evaluate_target_health = local.frontend_alias_target.evaluate_target_health
  }
}
