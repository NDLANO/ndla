# This main file contains the NS records for each hosted zone under ndla.no

resource "aws_route53_record" "filer-ndla-no-NS" {
  zone_id = "${var.tld_zone_id}"
  name = "${aws_route53_zone.filer-ndla-no.name}."
  type = "NS"
  ttl = "3600"
  records = [ "${aws_route53_zone.filer-ndla-no.name_servers}" ]
}

resource "aws_route53_record" "ndlap4-ndla-no-NS" {
  zone_id = "${var.tld_zone_id}"
  name = "${aws_route53_zone.ndlap4-ndla-no.name}."
  type = "NS"
  ttl = "3600"
  records = [ "${aws_route53_zone.ndlap4-ndla-no.name_servers}" ]
}

resource "aws_route53_record" "test-ndla-no-NS" {
  zone_id = "${var.tld_zone_id}"
  name = "${aws_route53_zone.test-ndla-no.name}."
  type = "NS"
  ttl = "3600"
  records = [ "${aws_route53_zone.test-ndla-no.name_servers}" ]
}

resource "aws_route53_record" "test2-ndla-no-NS" {
  zone_id = "${var.tld_zone_id}"
  name = "${aws_route53_zone.test2-ndla-no.name}."
  type = "NS"
  ttl = "3600"
  records = [ "${aws_route53_zone.test2-ndla-no.name_servers}" ]
}

resource "aws_route53_record" "test3-ndla-no-NS" {
  zone_id = "${var.tld_zone_id}"
  name = "${aws_route53_zone.test3-ndla-no.name}."
  type = "NS"
  ttl = "3600"
  records = [ "${aws_route53_zone.test3-ndla-no.name_servers}" ]
}
