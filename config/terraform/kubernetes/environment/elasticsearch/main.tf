data "aws_caller_identity" "current" {}
locals {
  domain_name = "${replace(var.env_name, "_", "-")}-${var.component_name}"
}

# TODO: Delete aws_elasticsearch_domain from config if all environments are migrated
resource "aws_elasticsearch_domain" "es" {
  count                 = var.keep_old_elasticsearch ? 1 : 0
  domain_name           = local.domain_name
  elasticsearch_version = var.elasticsearch_version

  cluster_config {
    instance_type  = var.instance_type
    instance_count = var.instance_count
  }

  ebs_options {
    ebs_enabled = true
    volume_size = var.volume_size
    volume_type = "gp2"
  }

  vpc_options {
    subnet_ids         = var.subnet_id
    security_group_ids = var.security_group_ids
  }

  tags = {
    Customer    = "NDLA"
    Environment = var.env_name
    Component   = var.component_name
    Name        = "${var.env_name}-${var.component_name}"
  }

  access_policies = <<CONFIG
  {
      "Version": "2012-10-17",
      "Statement": [
          {
              "Action": "es:*",
              "Principal": "*",
              "Effect": "Allow",
              "Resource": "arn:aws:es:${var.aws_region}:${data.aws_caller_identity.current.account_id}:domain/${local.domain_name}/*"
          }
      ]
  }
  CONFIG
}

resource "helm_release" "helm-es-np" {
  namespace  = var.elasticsearch_namespace
  chart      = "elasticsearch"
  repository = var.helm_repo_name
  name       = "${local.domain_name}-np-elasticsearch"
  timeout    = "600"

  set {
    name  = "updateStrategy"
    value = "OnDelete"
  }

  set {
    name  = "clusterName"
    value = "${local.domain_name}-np"
  }

  set {
    name = "image"
    value = "950645517739.dkr.ecr.eu-central-1.amazonaws.com/ndla/search-engine"
  }

  set {
    name  = "imageTag"
    value = "d63726c"
  }

  set {
    name  = "persistence.enabled"
    value = "false"
  }
}
