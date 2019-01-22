module "api-gateway-postgres" {
  source = "./database"

  name = "api-gateway"
  env_name = "${var.env_name}"

  subnet_ids = ["${module.vpc.private_subnets}"]
  security_group_id = "${module.eks.worker_security_group_id}"

  instance_class = "${lookup(var.db_components, "api_gateway_instance_type", "db.t2.micro")}"
}


resource "aws_route53_record" "api_gateway" {
  count = "${local.create_dns_records ? 1 : 0}"
  zone_id = "${aws_route53_zone.public.zone_id}"
  name    = "api-gateway"
  type    = "A"

  alias {
    name                   = "${var.ingress_domain_name}"
    zone_id                = "${local.elb_route_53_zone_ids[local.aws_region]}"
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "root_record" {
  count = "${local.create_dns_records ? 1 : 0}"
  zone_id = "${aws_route53_zone.public.zone_id}"
  name    = "${local.domain_name}"
  type    = "A"

  alias {
    name                   = "${var.ingress_domain_name}"
    zone_id                = "${local.elb_route_53_zone_ids[local.aws_region]}"
    evaluate_target_health = true
  }
}

