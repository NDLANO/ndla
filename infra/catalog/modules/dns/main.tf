resource "aws_route53_delegation_set" "main" {
  count = var.env_name != "prod" ? 1 : 0
}

resource "aws_kms_key" "hosted_zone_kms_key" {
  provider                 = aws.virginia
  customer_master_key_spec = "ECC_NIST_P256"
  deletion_window_in_days  = 7
  key_usage                = "SIGN_VERIFY"
  policy = jsonencode({
    Statement = [
      {
        Action = [
          "kms:DescribeKey",
          "kms:GetPublicKey",
          "kms:Sign",
          "kms:Verify",
        ],
        Effect = "Allow"
        Principal = {
          Service = "dnssec-route53.amazonaws.com"
        }
        Resource = "*"
        Sid      = "Allow Route 53 DNSSEC Service",
      },
      {
        Action = "kms:*"
        Effect = "Allow"
        Principal = {
          AWS = "arn:aws:iam::${var.account_id}:root"
        }
        Resource = "*"
        Sid      = "Enable IAM User Permissions"
      },
    ]
    Version = "2012-10-17"
  })
}

resource "aws_route53_zone" "env-ndla-no" {
  name              = var.dns_root_domain
  delegation_set_id = try(aws_route53_delegation_set.main[0].id, null)
  comment           = var.dns_root_domain
  tags = {
    Customer = "NDLA"
    Name     = var.dns_root_domain
  }

  lifecycle {
    prevent_destroy = true
  }
}

resource "aws_route53_key_signing_key" "hosted_zone_key_signing_key" {
  provider                   = aws.virginia
  hosted_zone_id             = aws_route53_zone.env-ndla-no.id
  key_management_service_arn = aws_kms_key.hosted_zone_kms_key.arn
  name                       = "${var.dns_root_domain}-signing-key"
}

resource "aws_route53_hosted_zone_dnssec" "hosted_zone_dnssec" {
  hosted_zone_id = aws_route53_key_signing_key.hosted_zone_key_signing_key.hosted_zone_id
}

resource "aws_route53_record" "grafana-env-ndla-no" {
  count   = local.ingress_domain_name != "" ? 1 : 0
  zone_id = aws_route53_zone.env-ndla-no.id
  name    = "grafana.${var.dns_root_domain}"
  type    = "A"

  alias {
    name                   = local.ingress_domain_name
    zone_id                = local.ingress_zone_id
    evaluate_target_health = true
  }
}

module "prod" {
  source = "./prod"
  count  = var.env_name == "prod" ? 1 : 0

  providers = {
    aws.virginia = aws.virginia
  }

  env_name            = var.env_name
  zone_id             = aws_route53_zone.env-ndla-no.zone_id
  ingress_domain_name = local.ingress_domain_name
  ingress_zone_id     = local.ingress_zone_id
}
