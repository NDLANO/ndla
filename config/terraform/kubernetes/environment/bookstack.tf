locals {
  bookstack_availability_zone = "eu-west-1b"
}

module "bookstack-mysql" {
  count  = var.enable_bookstack ? 1 : 0
  source = "./database"

  name     = "bookstack"
  env_name = var.env_name

  availability_zone = local.bookstack_availability_zone
  multi_az          = false

  subnet_ids        = module.vpc.private_subnets
  security_group_id = [aws_security_group.worker_group_sg.id]

  instance_class       = lookup(var.db_components, "bookstack_instance_type", "db.t3.micro")
  alarms_sns_topic_arn = module.rds_cloudwatch_sns_alarm.sns_topic_arn

  port = "3306"

  engine               = "mysql"
  engine_version       = var.mysql_engine_version
  db_family            = "mysql8.0"
  major_engine_version = "8.0"
  performance_insights = false
}

resource "aws_ebs_volume" "bookstack-persistent-volume" {
  count = var.enable_bookstack ? 1 : 0
  tags = {
    Name = "${var.env_name}-bookstack-persistent-volume"
  }
  type                 = "gp2"
  size                 = 100
  availability_zone    = local.bookstack_availability_zone
  multi_attach_enabled = false
}

resource "aws_ebs_volume" "bookstack-sitemap-volume" {
  count = var.enable_bookstack_cronjob ? 1 : 0
  tags = {
    Name = "${var.env_name}-bookstack-sitemap-volume"
  }
  type                 = "gp3"
  size                 = 1
  availability_zone    = local.bookstack_availability_zone
  multi_attach_enabled = false
}

resource "aws_route53_record" "kvalitet-bookstack" {
  count   = local.create_dns_records && var.enable_bookstack && var.env_name != "prod" ? 1 : 0
  zone_id = aws_route53_zone.env-ndla-no[count.index].id
  name    = "kvalitet"
  type    = "A"

  alias {
    name                   = var.ingress_domain_name
    zone_id                = local.elb_route_53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "kvalitet-bookstack-prod" {
  count   = local.create_dns_records && var.env_name == "prod" ? 1 : 0
  zone_id = local.env_ndla_no_zone_id
  name    = "kvalitet"
  type    = "A"

  alias {
    name                   = var.ingress_domain_name
    zone_id                = local.elb_route_53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

output "bookstack-data" {
  sensitive = true
  value = {
    bookstack_availability_zone = local.bookstack_availability_zone
    bookstack_persistent_volume = aws_ebs_volume.bookstack-persistent-volume.*.id
    bookstack_sitemap_volume    = var.enable_bookstack_cronjob ? aws_ebs_volume.bookstack-sitemap-volume.*.id[0] : null
    database                    = module.bookstack-mysql.*.database-details
  }
}
