resource "aws_route53_record" "liste" {
  count   = local.create_dns_records ? 1 : 0
  zone_id = aws_route53_zone.public.zone_id
  name    = "liste"
  type    = "A"

  alias {
    name                   = var.ingress_domain_name
    zone_id                = local.elb_route_53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "liste-env" {
  count   = local.create_dns_records && var.env_name != "prod" ? 1 : 0
  zone_id = aws_route53_zone.env-ndla-no[count.index].id
  name    = "liste"
  type    = "A"

  alias {
    name                   = var.ingress_domain_name
    zone_id                = local.elb_route_53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "listing-frontend-old-env" {
  count   = local.create_dns_records && var.env_name != "prod" ? 1 : 0
  zone_id = aws_route53_zone.env-ndla-no[count.index].id
  name    = "listing-frontend"
  type    = "A"

  alias {
    name                   = var.ingress_domain_name
    zone_id                = local.elb_route_53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}
