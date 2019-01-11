# This main file contains the NS records for each hosted zone under ndla.no

resource "aws_acm_certificate" "cert" {
  domain_name = "ndla.no"
  subject_alternative_names = ["*.ndla.no", "*.api.ndla.no"]
  validation_method = "DNS"
}

resource "aws_route53_record" "cert_validation" {
  count = 2
  name = "${lookup(aws_acm_certificate.cert.domain_validation_options[count.index], "resource_record_name")}"
  type = "${lookup(aws_acm_certificate.cert.domain_validation_options[count.index], "resource_record_type")}"

  # Look up zone_id for the domain. Default to var.route53_public_zone_id
  zone_id = "${var.tld_zone_id}"
  records = ["${lookup(aws_acm_certificate.cert.domain_validation_options[count.index], "resource_record_value")}"]
  ttl = 60
}

resource "aws_acm_certificate_validation" "cert_validation" {
  certificate_arn = "${aws_acm_certificate.cert.arn}"
}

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

# Can only be created when we have dns.
output "ndla-no_certificate_arn" {
  value = "${aws_acm_certificate.cert.*.arn}"
}
