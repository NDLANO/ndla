# This main file contains the NS records for each hosted zone under ndla.no

resource "aws_acm_certificate" "cert" {
  count = "${var.env_name == "prod" ? 1 : 0}"
  domain_name = "ndla.no"
  subject_alternative_names = ["*.ndla.no", "*.api.ndla.no"]
  validation_method = "DNS"
}

resource "aws_route53_record" "cert_validation" {
  count = "${var.env_name == "prod" ? 2 : 0}"
  name = "${lookup(aws_acm_certificate.cert[0].domain_validation_options[count.index], "resource_record_name")}"
  type = "${lookup(aws_acm_certificate.cert[0].domain_validation_options[count.index], "resource_record_type")}"

  # Look up zone_id for the domain. Default to var.route53_public_zone_id
  zone_id = "${aws_route53_zone.ndla-no[0].zone_id}"
  records = ["${lookup(aws_acm_certificate.cert[0].domain_validation_options[count.index], "resource_record_value")}"]
  ttl = 60
}

resource "aws_acm_certificate_validation" "cert_validation" {
  count = "${var.env_name == "prod" ? 1 : 0}"
  certificate_arn = "${aws_acm_certificate.cert[0].arn}"
}

resource "aws_route53_record" "filer-ndla-no-NS" {
  zone_id = "${aws_route53_zone.ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "${aws_route53_zone.filer-ndla-no[0].name}."
  type = "NS"
  ttl = "3600"
  records = "${aws_route53_zone.filer-ndla-no[0].name_servers}"
}

resource "aws_route53_record" "ndlap4-ndla-no-NS" {
  zone_id = "${aws_route53_zone.ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "${aws_route53_zone.ndlap4-ndla-no[0].name}."
  type = "NS"
  ttl = "3600"
  records = "${aws_route53_zone.ndlap4-ndla-no[0].name_servers}"
}

resource "aws_route53_record" "test-ndla-no-NS" {
  zone_id = "${aws_route53_zone.ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "${aws_route53_zone.test-ndla-no[0].name}."
  type = "NS"
  ttl = "3600"
  records = "${aws_route53_zone.test-ndla-no[0].name_servers}"
}

resource "aws_route53_record" "test2-ndla-no-NS" {
  zone_id = "${aws_route53_zone.ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "${aws_route53_zone.test2-ndla-no[0].name}."
  type = "NS"
  ttl = "3600"
  records = "${aws_route53_zone.test2-ndla-no[0].name_servers}"
}

resource "aws_route53_record" "test3-ndla-no-NS" {
  zone_id = "${aws_route53_zone.ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "${aws_route53_zone.test3-ndla-no[0].name}."
  type = "NS"
  ttl = "3600"
  records = "${aws_route53_zone.test3-ndla-no[0].name_servers}"
}

output "ndla-no_zone_id" {
  value = "${aws_route53_zone.ndla-no.*.zone_id}"
}

# Can only be created when we have dns.
output "ndla-no_certificate_arn" {
  value = "${aws_acm_certificate.cert.*.arn}"
}
