resource "aws_route53_delegation_set" "main" {}

# Can be removed when going live
resource "aws_route53_zone" "beta_sti" {
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "beta.sti.ndla.no"
  delegation_set_id = "${aws_route53_delegation_set.main.id}"
  comment = "beta.sti.ndla.no"

  tags {
    Customer = "NDLA"
    Environment = "${var.env_name}"
    Name = "beta.sti.ndla.no"
  }

}

# Can be removed when going live
resource "aws_route53_zone" "beta" {
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "beta.ndla.no"
  delegation_set_id = "${aws_route53_delegation_set.main.id}"
  comment = "beta.ndla.no"

  tags {
    Customer = "NDLA"
    Environment = "${var.env_name}"
    Name = "beta.ndla.no"
  }
}

# Can be removed when going live
resource "aws_route53_zone" "liste" {
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "liste.ndla.no"
  delegation_set_id = "${aws_route53_delegation_set.main.id}"
  comment = "liste.ndla.no"

  tags {
    Customer = "NDLA"
    Environment = "${var.env_name}"
    Name = "liste.ndla.no"
  }
}

# prod dns should not have env_name-prefix
resource "aws_route53_zone" "public" {
  name = "${replace("${var.env_name}.api.ndla.no", "prod.", "")}"
  delegation_set_id = "${aws_route53_delegation_set.main.id}"
  comment = "${var.env_name}.api.ndla.no"

  tags {
    Customer = "NDLA"
    Environment = "${var.env_name}"
    Name = "${var.env_name}.api.ndla.no"
  }
}

resource "aws_route53_zone" "private" {
  name   = "ndla-local"
  vpc_id = "${aws_vpc.vpc.id}"
  comment = "${var.env_name}.local"

  tags {
    Customer = "NDLA"
    Environment = "${var.env_name}"
    Name = "${var.env_name}.local"
  }
}

# Wildcard-certificate

locals {
  domain_list = "${compact(split(",",lookup(local.additional_domains, var.env_name, "")))}" # List of additional domains for env
}

resource "aws_acm_certificate" "cert" {
  domain_name = "*.${replace("${var.env_name}.api.ndla.no", "prod.", "")}"
  subject_alternative_names = "${concat(local.domain_list, list(replace("${var.env_name}.api.ndla.no", "prod.", "")))}"
  validation_method = "DNS"
}

resource "aws_route53_record" "cert_validation" {
  count = "${length(local.domain_list) + 1}"
  name = "${lookup(aws_acm_certificate.cert.domain_validation_options[count.index], "resource_record_name")}"
  type = "${lookup(aws_acm_certificate.cert.domain_validation_options[count.index], "resource_record_type")}"

  # Look up zone_id for the domain. Default to var.route53_public_zone_id
  zone_id = "${aws_route53_zone.public.zone_id}"
  records = ["${lookup(aws_acm_certificate.cert.domain_validation_options[count.index], "resource_record_value")}"]
  ttl = 60
}

resource "aws_acm_certificate_validation" "cert_validation" {
  certificate_arn = "${aws_acm_certificate.cert.arn}"
}

# Add NS to base zone
resource "aws_route53_record" "api-ndla-no-NS" {
  zone_id = "${element(module.route53_dns.ndla-no_zone_id, 0)}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "${aws_route53_zone.public.name}."
  type = "NS"
  ttl = "3600"
  records = [ "${aws_route53_zone.public.name_servers}" ]
}

# Can be removed when going live
resource "aws_route53_record" "beta-ndla-no-NS" {
  zone_id = "${element(module.route53_dns.ndla-no_zone_id, 0)}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "${aws_route53_zone.beta.name}."
  type = "NS"
  ttl = "3600"
  records = [ "${aws_route53_zone.beta.name_servers}" ]
}

# Can be removed when going live
resource "aws_route53_record" "beta_sti-ndla-no-NS" {
  zone_id = "${element(module.route53_dns.ndla-no_zone_id, 0)}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "${aws_route53_zone.beta_sti.name}."
  type = "NS"
  ttl = "3600"
  records = [ "${aws_route53_zone.beta_sti.name_servers}" ]
}

# Can be removed when going live
resource "aws_route53_record" "liste-ndla-no-NS" {
  zone_id = "${element(module.route53_dns.ndla-no_zone_id, 0)}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "${aws_route53_zone.liste.name}."
  type = "NS"
  ttl = "3600"
  records = [ "${aws_route53_zone.liste.name_servers}" ]
}

output "public_dns_name" {
  value = "${aws_route53_zone.public.name}"
}

output "public_nameservers" {
  value = "${aws_route53_zone.public.name_servers}"
}

# Module is used simply to keep the code separated
module "route53_dns" {
  source = "./route53_dns"
  delegation_set_id = "${aws_route53_delegation_set.main.id}"
  env_name = "${var.env_name}"
}
