resource "aws_route53_delegation_set" "main" {
}

resource "aws_route53_zone" "public" {
  name              = local.domain_name
  delegation_set_id = aws_route53_delegation_set.main.id
  comment           = "${local.domain_name} (k8s)"

  tags = {
    Customer    = "NDLA"
    Environment = var.env_name
    Name        = local.domain_name
  }
}


resource "aws_route53_record" "dashboard_domain_name" {
  count   = local.create_dashboard_dns_records ? 1 : 0
  zone_id = aws_route53_zone.public.zone_id
  name    = "dashboard"
  type    = "A"

  alias {
    name                   = var.dashboard_ingress_domain_name
    zone_id                = local.elb_route_53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "dashboard_domain_name_env" {
  count   = local.create_dashboard_dns_records && var.env_name != "prod" ? 1 : 0
  zone_id = aws_route53_zone.env-ndla-no[count.index].zone_id
  name    = "dashboard"
  type    = "A"

  alias {
    name                   = var.dashboard_ingress_domain_name
    zone_id                = local.elb_route_53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

resource "aws_route53_zone" "env-ndla-no" {
  count             = local.create_dns_records && var.env_name != "prod" ? 1 : 0
  name              = "${var.env_name}.ndla.no"
  delegation_set_id = aws_route53_delegation_set.main.id
  comment           = "${var.env_name}.ndla.no"
  tags = {
    Customer    = "NDLA"
    Environment = var.env_name
    Name        = "${var.env_name}.ndla.no"
  }
}

