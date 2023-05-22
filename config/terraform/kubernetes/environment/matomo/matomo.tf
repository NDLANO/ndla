locals {
  matomo_namespace = "default"
  matomo_zone      = "eu-west-1c"
}

module "matomo-mysql" {
  source = "../database"

  name     = "matomo"
  env_name = var.env_name

<<<<<<< HEAD
  subnet_ids        = var.db_vpc_private_subnets
  security_group_id = var.db_eks_worker_security_group_id
  instance_class       = lookup(var.db_components, "matomo_instance_type", "db.t3.micro")
=======
  subnet_ids           = var.db_vpc_private_subnets
  security_group_id    = var.db_eks_worker_security_group_id
  instance_class       = lookup(var.db_components, "matomo_instance_type", "db.t3.medium")
>>>>>>> master
  alarms_sns_topic_arn = var.db_alarms_sns_topic_arn

  availability_zone = local.matomo_zone
  multi_az          = false

  port = "3306"

  engine               = "mysql"
  engine_version       = "8.0"
  db_family            = "mysql8.0"
  major_engine_version = "8.0"
  performance_insights = false
}

resource "aws_ebs_volume" "matomo-persistent-volume" {
  tags = {
    Name = "${var.env_name}-matomo-ebs-volume"
  }
  type                 = "gp3"
  size                 = 30
  availability_zone    = local.matomo_zone
  multi_attach_enabled = false
}


module "metabase-postgres" {
  source = "../database"

  name     = "metabase"
  env_name = var.env_name

  subnet_ids        = var.db_vpc_private_subnets
  security_group_id = var.db_eks_worker_security_group_id

  instance_class = lookup(
    var.db_components,
    "metabase_instance_type",
    "db.t3.micro",
  )
  alarms_sns_topic_arn = var.db_alarms_sns_topic_arn
}
