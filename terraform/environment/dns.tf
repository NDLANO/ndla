data "terraform_remote_state" "auth0" {
  backend = "s3"

  config = {
    bucket = "terraform-state-files.ndla"
    key    = "kubernetes/${var.env_name}-auth0.tfstate"
    region = "eu-central-1"
  }
}

resource "aws_route53_delegation_set" "main" {
}

resource "aws_route53_zone" "env-ndla-no" {
  count             = local.create_dns_records && var.env_name != "prod" ? 1 : 0
  name              = "${var.env_name}.ndla.no"
  delegation_set_id = aws_route53_delegation_set.main.id
  comment           = "${var.env_name}.ndla.no"
  tags = {
    Customer = "NDLA"
    Name     = "${var.env_name}.ndla.no"
  }
}

resource "aws_route53_record" "grafana-env-ndla-no" {
  count   = local.create_dns_records && var.env_name != "prod" ? 1 : 0
  zone_id = aws_route53_zone.env-ndla-no[count.index].id
  name    = "grafana"
  type    = "A"

  alias {
    name                   = var.ingress_domain_name
    zone_id                = local.elb_route_53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "auth0_login_domain" {
  count   = local.create_dns_records && var.env_name != "prod" ? 1 : 0
  zone_id = aws_route53_zone.env-ndla-no[count.index].id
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
