resource "aws_route53_zone" "dev-ndla-no" {
  name = "dev.ndla.no"
  delegation_set_id = "${var.delegation_set_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  comment = "dev.ndla.no"
  tags {
    Customer = "NDLA"
    Environment = "${var.env_name}"
    Name = "dev.ndla.no"
  }
}

resource "aws_route53_record" "wildcard-dev-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.dev-ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "*.dev.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["admin.ndla.no."]
}
