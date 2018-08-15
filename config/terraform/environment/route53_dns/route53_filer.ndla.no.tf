resource "aws_route53_zone" "filer-ndla-no" {
  name = "filer.ndla.no"
  delegation_set_id = "${var.delegation_set_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  comment = "filer.ndla.no"
  tags {
    Customer = "NDLA"
    Environment = "${var.env_name}"
    Name = "filer.ndla.no"
  }
}

resource "aws_route53_record" "ftp-filer-ndla-no-A" {
  zone_id = "${aws_route53_zone.filer-ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "ftp.filer.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["63.247.140.181"]
}

resource "aws_route53_record" "wildcard-filer-ndla-no-A" {
  zone_id = "${aws_route53_zone.filer-ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "*.filer.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["146.192.239.104"]
}

resource "aws_route53_record" "filer-ndla-no-A" {
  zone_id = "${aws_route53_zone.filer-ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "filer.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["146.192.239.104"]
}
