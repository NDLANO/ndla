# =====================================================================
# Edlib Meilisearch
#
# Search backend for the Edlib Hub (Laravel Scout `meilisearch` driver).
# Meilisearch is a single-node application, so this gives it a dedicated
# EBS volume in a fixed Availability Zone. The Kubernetes Deployment in
# `terraform/kubernetes/edlib_meilisearch.tf` mounts this volume and is
# pinned to the same AZ via a node-affinity rule.
# =====================================================================

locals {
  edlib_meilisearch_availability_zone = "eu-west-1a"
}

resource "aws_ebs_volume" "edlib_meilisearch" {
  count = var.enable_edlib && var.env_name != "local" ? 1 : 0

  type                 = "gp3"
  size                 = 20
  availability_zone    = local.edlib_meilisearch_availability_zone
  multi_attach_enabled = false

  tags = {
    Name = "${var.env_name}-edlib-meilisearch"
  }
}

resource "random_password" "edlib_meilisearch_master_key" {
  count   = var.enable_edlib && var.env_name != "local" ? 1 : 0
  length  = 32
  special = false

  lifecycle {
    ignore_changes = [
      length,
      special,
    ]
  }
}

resource "aws_secretsmanager_secret" "edlib_meilisearch_master_key" {
  count       = var.enable_edlib && var.env_name != "local" ? 1 : 0
  name        = "${var.env_name}-edlib-meilisearch-master-key"
  description = "Master key for the Edlib Meilisearch instance"
}

resource "aws_secretsmanager_secret_version" "edlib_meilisearch_master_key" {
  count         = var.enable_edlib && var.env_name != "local" ? 1 : 0
  secret_id     = aws_secretsmanager_secret.edlib_meilisearch_master_key[0].id
  secret_string = random_password.edlib_meilisearch_master_key[0].result
}
