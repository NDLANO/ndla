# This main file contains the NS records for each hosted zone under ndla.no

resource "aws_route53_record" "bak-ndla-no-NS" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "${aws_route53_zone.bak-ndla-no.name}."
  type = "NS"
  ttl = "3600"
  records = [ "${aws_route53_zone.bak-ndla-no.name_servers}" ]
}

resource "aws_route53_record" "beta-ndla-no-NS" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "${aws_route53_zone.beta-ndla-no.name}."
  type = "NS"
  ttl = "3600"
  records = [ "${aws_route53_zone.beta-ndla-no.name_servers}" ]
}

resource "aws_route53_record" "dev-ndla-no-NS" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "${aws_route53_zone.dev-ndla-no.name}."
  type = "NS"
  ttl = "3600"
  records = [ "${aws_route53_zone.dev-ndla-no.name_servers}" ]
}

resource "aws_route53_record" "filer-ndla-no-NS" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "${aws_route53_zone.filer-ndla-no.name}."
  type = "NS"
  ttl = "3600"
  records = [ "${aws_route53_zone.filer-ndla-no.name_servers}" ]
}

resource "aws_route53_record" "hotel-ndla-no-NS" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "${aws_route53_zone.hotel-ndla-no.name}."
  type = "NS"
  ttl = "3600"
  records = [ "${aws_route53_zone.hotel-ndla-no.name_servers}" ]
}

resource "aws_route53_record" "ndlap4-ndla-no-NS" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "${aws_route53_zone.ndlap4-ndla-no.name}."
  type = "NS"
  ttl = "3600"
  records = [ "${aws_route53_zone.ndlap4-ndla-no.name_servers}" ]
}

resource "aws_route53_record" "test-ndla-no-NS" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "${aws_route53_zone.test-ndla-no.name}."
  type = "NS"
  ttl = "3600"
  records = [ "${aws_route53_zone.test-ndla-no.name_servers}" ]
}

resource "aws_route53_record" "test2-ndla-no-NS" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "${aws_route53_zone.test2-ndla-no.name}."
  type = "NS"
  ttl = "3600"
  records = [ "${aws_route53_zone.test2-ndla-no.name_servers}" ]
}

resource "aws_route53_record" "test3-ndla-no-NS" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "${aws_route53_zone.test3-ndla-no.name}."
  type = "NS"
  ttl = "3600"
  records = [ "${aws_route53_zone.test3-ndla-no.name_servers}" ]
}

