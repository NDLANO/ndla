resource "aws_route53_record" "listing_frontend" {
  count = "${local.create_dns_records ? 1 : 0}"
  zone_id = "${aws_route53_zone.public.zone_id}"
  name    = "listing-frontend"
  type    = "A"

  alias {
    name                   = "${var.ingress_domain_name}"
    zone_id                = "${local.elb_route_53_zone_ids[local.aws_region]}"
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "liste" {
  count = "${local.create_dns_records ? 1 : 0}"
  zone_id = "${aws_route53_zone.public.zone_id}"
  name    = "liste"
  type    = "A"

  alias {
    name                   = "${var.ingress_domain_name}"
    zone_id                = "${local.elb_route_53_zone_ids[local.aws_region]}"
    evaluate_target_health = true
  }
}
