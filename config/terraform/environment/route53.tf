resource "aws_route53_delegation_set" "main" {
}

# prod dns should not have env_name-prefix
resource "aws_route53_zone" "public" {
  name              = replace("${var.env_name}.api.ndla.no", "prod.", "")
  delegation_set_id = aws_route53_delegation_set.main.id
  comment           = "${var.env_name}.api.ndla.no"

  tags = {
    Customer    = "NDLA"
    Environment = var.env_name
    Name        = "${var.env_name}.api.ndla.no"
  }
}

resource "aws_route53_zone" "private" {
  name    = "ndla-local"
  comment = "${var.env_name}.local"

  vpc {
    vpc_id = aws_vpc.vpc.id
  }

  tags = {
    Customer    = "NDLA"
    Environment = var.env_name
    Name        = "${var.env_name}.local"
  }
}

# Wildcard-certificate
locals {
  domain_list = compact(
    split(",", lookup(local.additional_domains, var.env_name, "")),
  ) # List of additional domains for env
  cert_list = concat(
    module.route53_dns.ndla-no_certificate_arn,
    [aws_acm_certificate.cert.arn],
  ) # List of certificates to be used.
}

resource "aws_acm_certificate" "cert" {
  domain_name = "*.${replace("${var.env_name}.api.ndla.no", "prod.", "")}"
  subject_alternative_names = concat(
    local.domain_list,
    [replace("${var.env_name}.api.ndla.no", "prod.", "")],
  )
  validation_method = "DNS"
}

resource "aws_route53_record" "cert_validation" {
  count = length(local.domain_list) + 1
  name  = aws_acm_certificate.cert.domain_validation_options[count.index]["resource_record_name"]
  type  = aws_acm_certificate.cert.domain_validation_options[count.index]["resource_record_type"]

  # Look up zone_id for the domain. Default to var.route53_public_zone_id
  zone_id = aws_route53_zone.public.zone_id
  # TF-UPGRADE-TODO: In Terraform v0.10 and earlier, it was sometimes necessary to
  # force an interpolation expression to be interpreted as a list by wrapping it
  # in an extra set of list brackets. That form was supported for compatibilty in
  # v0.11, but is no longer supported in Terraform v0.12.
  #
  # If the expression in the following list itself returns a list, remove the
  # brackets to avoid interpretation as a list of lists. If the expression
  # returns a single list item then leave it as-is and remove this TODO comment.
  records = [aws_acm_certificate.cert.domain_validation_options[count.index]["resource_record_value"]]
  ttl     = 60
}

resource "aws_acm_certificate_validation" "cert_validation" {
  certificate_arn = aws_acm_certificate.cert.arn
}

# Add NS to base zone
resource "aws_route53_record" "api-ndla-no-NS" {
  zone_id = element(module.route53_dns.ndla-no_zone_id, 0)
  count   = var.env_name == "prod" ? 1 : 0
  name    = "${aws_route53_zone.public.name}."
  type    = "NS"
  ttl     = "3600"
  records = aws_route53_zone.public.name_servers
}

# Explanation-frontend urls
resource "aws_route53_record" "explanation-frontend-test-A" {
  count   = var.env_name == "test" ? 1 : 0
  zone_id = aws_route53_zone.public.id
  name    = "explanations-frontend"
  type    = "A"
  alias {
    evaluate_target_health = false
    name                   = "explanations-app-test-133112103.eu-west-1.elb.amazonaws.com"
    zone_id                = "Z32O12XQLNTSW2"
  }
}

resource "aws_route53_record" "explanation-frontend-staging-A" {
  count   = var.env_name == "staging" ? 1 : 0
  zone_id = aws_route53_zone.public.id
  name    = "explanations-frontend"
  type    = "A"

  alias {
    evaluate_target_health = false
    name                   = "explanations-app-staging-258631996.eu-west-1.elb.amazonaws.com"
    zone_id                = "Z32O12XQLNTSW2"
  }
}

resource "aws_route53_record" "explanation-frontend-prod-A" {
  count   = var.env_name == "prod" ? 1 : 0
  zone_id = aws_route53_zone.public.id
  name    = "explanations-frontend"
  type    = "A"

  alias {
    evaluate_target_health = false
    name                   = "explanations-app-prod-863092824.eu-west-1.elb.amazonaws.com"
    zone_id                = "Z32O12XQLNTSW2"
  }
}

output "public_dns_name" {
  value = aws_route53_zone.public.name
}

output "public_nameservers" {
  value = aws_route53_zone.public.name_servers
}

# Module is used simply to keep the code separated
module "route53_dns" {
  source            = "./route53_dns"
  delegation_set_id = aws_route53_delegation_set.main.id
  env_name          = var.env_name
}

