resource "aws_route53_zone" "bak-ndla-no" {
  name = "bak.ndla.no"
  delegation_set_id = "${var.delegation_set_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  comment = "bak.ndla.no"
  tags {
    Customer = "NDLA"
    Environment = "${var.env_name}"
    Name = "bak.ndla.no"
  }
}

resource "aws_route53_record" "wildcard-bak-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.bak-ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "*.bak.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["bak.ndla.no."]
}
