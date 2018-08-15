resource "aws_route53_zone" "hotel-ndla-no" {
  name = "hotel.ndla.no"
  delegation_set_id = "${var.delegation_set_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  comment = "hotel.ndla.no"
  tags {
    Customer = "NDLA"
    Environment = "${var.env_name}"
    Name = "hotel.ndla.no"
  }
}

resource "aws_route53_record" "geo-hotel-ndla-no-A" {
  zone_id = "${aws_route53_zone.hotel-ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "geo.hotel.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["146.192.239.104"]
}

resource "aws_route53_record" "wildcard-hotel-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.hotel-ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "*.hotel.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["hotel.ndla.no."]
}

resource "aws_route53_record" "hotel-ndla-no-A" {
  zone_id = "${aws_route53_zone.hotel-ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "hotel.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["193.169.42.94"]
}
