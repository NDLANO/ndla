resource "aws_route53_record" "editorial_frontend" {
  zone_id = "${aws_route53_zone.public.zone_id}"
  name    = "editorial-frontend"
  type    = "A"

  alias {
    name                   = "${var.ingress_domain_name}"
    zone_id                = "${local.elb_route_53_zone_ids[local.aws_region]}"
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "ed" {
  zone_id = "${aws_route53_zone.public.zone_id}"
  name    = "ed"
  type    = "A"

  alias {
    name                   = "${var.ingress_domain_name}"
    zone_id                = "${local.elb_route_53_zone_ids[local.aws_region]}"
    evaluate_target_health = true
  }
}

