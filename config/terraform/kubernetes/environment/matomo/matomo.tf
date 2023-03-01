locals {
  matomo_namespace = "default"
  matomo_zone      = "eu-west-1a"
}

module "matomo-mysql" {
  source = "../database"

  name     = "matomo"
  env_name = var.env_name

  subnet_ids        = var.db_vpc_private_subnets
  security_group_id = [module.eks.worker_security_group_id, aws_security_group.worker_group_sg.id]
  #security_group_id = []

  instance_class       = lookup(var.db_components, "matomo_instance_type", "db.t3.micro")
  alarms_sns_topic_arn = var.db_alarms_sns_topic_arn

  port = "3306"

  engine               = "mysql"
  engine_version       = "8.0"
  db_family            = "mysql8.0"
  major_engine_version = "8.0"
  performance_insights = false
}

resource "aws_ebs_volume" "matomo-persistent-volume" {
  tags = {
    Name = "${var.env_name}-matomo-persistent-volume"
  }
  type                 = "gp2"
  size                 = 30
  availability_zone    = local.matomo_zone
  multi_attach_enabled = false
}
