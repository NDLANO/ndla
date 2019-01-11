module "legacy_records" {
  source = "./lagacy_dns_records"
  env_name = "${local.env_name}"
  tld_zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  delegation_set_id = "${module.prod.route53_delegation_set_id}"
}

resource "aws_route53_zone" "ndla-no" {
  name = "ndla.no"
  comment = "ndla.no"
  tags {
    Customer = "NDLA"
    Environment = "${local.env_name}"
    Name = "ndla.no"
  }
}

# Add NS to base zone
resource "aws_route53_record" "api-ndla-no-NS" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  name = "${module.prod.route53_zone_name}."
  type = "NS"
  ttl = "3600"
  records = [ "${module.prod.route53_name_servers}" ]
}

resource "aws_route53_record" "explanation-frontend-prod-A" {
  zone_id = "${module.prod.route53_zone_id}"
  name    = "explanations-frontend"
  type    = "A"

  alias {
    evaluate_target_health = false
    name = "explanations-app-prod-863092824.eu-west-1.elb.amazonaws.com"
    zone_id = "Z32O12XQLNTSW2"
  }
}

# map it to root of domain as well
resource "aws_route53_record" "ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  name    = ""
  type    = "A"

  alias {
    name                   = "${module.prod.public_services_hostnames["proxy"]}"
    zone_id                = "${module.prod.elb_route53_zone_ids[${local.aws_region}]}"
    evaluate_target_health = true
  }
}

# Can be removed when going live
resource "aws_route53_record" "beta" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  name    = "beta"
  type    = "A"

  alias {
    name                   = "${module.prod.public_services_hostnames["proxy"]}"
    zone_id                = "${module.prod.elb_route53_zone_ids[${local.aws_region}]}"
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "stier" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  name    = "stier"
  type    = "A"

  alias {
    name                   = "${module.prod.public_services_hostnames["proxy"]}"
    zone_id                = "${module.prod.elb_route53_zone_ids[${local.aws_region}]}"
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "liste" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  name    = "liste"
  type    = "A"

  alias {
    name                   = "${module.prod.public_services_hostnames["listing_frontend"]}"
    zone_id                = "${module.prod.elb_route53_zone_ids[${local.aws_region}]}"
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "ed" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  name    = "ed"
  type    = "A"

  alias {
    name                   = "${module.prod.public_services_hostnames["ed_frontend"]}"
    zone_id                = "${module.prod.elb_route53_zone_ids[${local.aws_region}]}"
    evaluate_target_health = true
  }
}
