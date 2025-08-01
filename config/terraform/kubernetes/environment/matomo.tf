module "matomo" {
  source                          = "./matomo"
  count                           = var.enable_matomo ? 1 : 0
  env_name                        = var.env_name
  db_components                   = var.db_components
  db_alarms_sns_topic_arn         = aws_sns_topic.alert-topic.arn
  db_eks_worker_security_group_id = [aws_security_group.worker_group_sg.id]
  db_vpc_private_subnets          = module.vpc.private_subnets
  efs_sg_id                       = aws_security_group.efs_sg.id
  worker_private_subnets          = local.worker_private_subnets
  alarms_sns_topic_arn            = aws_sns_topic.alert-topic.arn
}

resource "aws_route53_record" "tall-env" {
  count   = local.create_dns_records && var.enable_matomo && var.env_name != "prod" ? 1 : 0
  name    = "tall"
  type    = "A"
  zone_id = aws_route53_zone.env-ndla-no[count.index].zone_id

  alias {
    name                   = var.ingress_domain_name
    zone_id                = local.elb_route_53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}


resource "aws_route53_record" "tall" {
  count   = local.create_dns_records && var.enable_matomo ? 1 : 0
  zone_id = aws_route53_zone.public.zone_id
  name    = "tall"
  type    = "A"

  alias {
    name                   = var.ingress_domain_name
    zone_id                = local.elb_route_53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "metabase" {
  count   = local.create_dns_records && var.enable_matomo ? 1 : 0
  zone_id = local.env_ndla_no_zone_id
  name    = "metabase"
  type    = "A"

  alias {
    name                   = var.ingress_domain_name
    zone_id                = local.elb_route_53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "airbyte" {
  count   = local.create_dns_records && var.enable_matomo ? 1 : 0
  zone_id = var.env_name == "prod" ? local.env_ndla_no_zone_id : aws_route53_zone.env-ndla-no[count.index].id
  name    = "airbyte"
  type    = "A"

  alias {
    name                   = var.ingress_domain_name
    zone_id                = local.elb_route_53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

locals {
  airbyte_bucket_name = "${replace(var.env_name, "_", "-")}.airbyte.ndla"
}

resource "aws_s3_bucket" "airbyte-storage-s3" {
  bucket = local.airbyte_bucket_name

  tags = {
    Name        = local.airbyte_bucket_name
    Environment = var.env_name
  }
}

output "airbyte-s3-bucket-name" {
  value = local.airbyte_bucket_name
}
