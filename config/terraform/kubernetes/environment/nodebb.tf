locals {
  nodebb-bucket-name = "${replace(var.env_name, "_", "-")}.nodebb.ndla"
  nodebb_availability_zone = "eu-west-1c"
}

resource "aws_route53_record" "nodebb-env" {
  count   = local.create_dns_records && var.env_name != "prod" ? 1 : 0
  zone_id = aws_route53_zone.env-ndla-no[count.index].id
  name    = "grupper"
  type    = "A"

  alias {
    name                   = var.ingress_domain_name
    zone_id                = local.elb_route_53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

module "nodebb-postgres" {
  source = "./database"

  name     = "nodebb"
  env_name = var.env_name

  subnet_ids        = module.vpc.private_subnets
  security_group_id = [aws_security_group.worker_group_sg.id]
  availability_zone = local.nodebb_availability_zone

  instance_class       = lookup(var.db_components, "image_api_instance_type", "db.t3.micro")
  alarms_sns_topic_arn = module.rds_cloudwatch_sns_alarm.sns_topic_arn
}
resource "aws_s3_bucket" "nodebb" {
  bucket = local.nodebb-bucket-name
  tags = {
    Customer = "NDLA"
    Name     = local.nodebb-bucket-name
  }
}
resource "aws_ebs_volume" "nodebb-persistent-volume" {
  tags = {
    Name = "${var.env_name}-nodebb-persistent-volume"
  }
  type                 = "gp2"
  size                 = 20
  availability_zone    = local.nodebb_availability_zone
  multi_attach_enabled = false
}