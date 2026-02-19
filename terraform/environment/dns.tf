data "terraform_remote_state" "auth0" {
  backend = "s3"

  config = {
    bucket = "terraform-state-files.ndla"
    key    = "kubernetes/${var.env_name}-auth0.tfstate"
    region = "eu-central-1"
  }
}

resource "aws_route53_delegation_set" "main" {
  count = var.env_name != "prod" ? 1 : 0
}

locals {
  dns_root_domain = var.env_name != "prod" ? "${var.env_name}.ndla.no" : "ndla.no"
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
          AWS = "arn:aws:iam::${data.aws_caller_identity.current.account_id}:root"
        }
        Resource = "*"
        Sid      = "Enable IAM User Permissions"
      },
    ]
    Version = "2012-10-17"
  })
}

resource "aws_route53_zone" "env-ndla-no" {
  count             = local.create_dns_records ? 1 : 0
  name              = local.dns_root_domain
  delegation_set_id = try(aws_route53_delegation_set.main[0].id, null)
  comment           = local.dns_root_domain
  tags = {
    Customer = "NDLA"
    Name     = local.dns_root_domain
  }

  lifecycle {
    prevent_destroy = true
  }
}

resource "aws_route53_key_signing_key" "hosted_zone_key_signing_key" {
  count                      = local.create_dns_records ? 1 : 0
  provider                   = aws.virginia
  hosted_zone_id             = aws_route53_zone.env-ndla-no[0].id
  key_management_service_arn = aws_kms_key.hosted_zone_kms_key.arn
  name                       = "${local.dns_root_domain}-signing-key"
}

resource "aws_route53_hosted_zone_dnssec" "hosted_zone_dnssec" {
  depends_on = [
    aws_route53_key_signing_key.hosted_zone_key_signing_key[0]
  ]
  hosted_zone_id = aws_route53_key_signing_key.hosted_zone_key_signing_key[0].hosted_zone_id
}

resource "aws_route53_record" "grafana-env-ndla-no" {
  count   = local.create_dns_records ? 1 : 0
  zone_id = aws_route53_zone.env-ndla-no[0].id
  name    = "grafana.${local.dns_root_domain}"
  type    = "A"

  alias {
    name                   = var.ingress_domain_name
    zone_id                = local.elb_route_53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "auth0_login_domain" {
  count   = local.create_dns_records ? 1 : 0
  zone_id = aws_route53_zone.env-ndla-no[0].id
  name    = "login"
  type    = "CNAME"
  ttl     = "300"
  records = [data.terraform_remote_state.auth0.outputs.auth0_custom_domain_record]
}

module "cert_manager_pod_identity" {
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = "2.7.0"

  name                          = "cert-manager"
  attach_cert_manager_policy    = true
  cert_manager_hosted_zone_arns = ["arn:aws:route53:::hostedzone/*"]

  associations = {
    this = {
      cluster_name    = module.eks_cluster.cluster_name
      namespace       = "cert-manager"
      service_account = "cert-manager"
    }
  }
}
