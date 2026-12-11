locals {
  matomo_namespace = "default"
  matomo_zone      = "eu-west-1c"
}

module "matomo-mysql" {
  source = "../database"

  name     = "matomo"
  env_name = var.env_name

  subnet_ids           = var.db_vpc_private_subnets
  security_group_id    = var.db_eks_worker_security_group_id
  instance_class       = lookup(var.db_components, "matomo_instance_type", "db.t4g.medium")
  alarms_sns_topic_arn = var.db_alarms_sns_topic_arn

  availability_zone = local.matomo_zone
  multi_az          = false

  port   = "3306"
  engine = "mysql"
  # renovate: datasource=endoflife-date depName=amazon-rds-mysql
  engine_version       = "8.4.13"
  db_family            = "mysql8.4"
  major_engine_version = "8.4"

  storage_size         = var.env_name == "prod" ? "200" : "100"
  swap_usage_threshold = 400000000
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

resource "aws_efs_file_system" "matomo-efs" {
  tags = {
    Name = "${var.env_name}-matomo-efs"
  }
  throughput_mode = "elastic"
}

resource "aws_efs_mount_target" "efs-mount-targets" {
  for_each        = toset(var.worker_private_subnets)
  file_system_id  = aws_efs_file_system.matomo-efs.id
  subnet_id       = each.value
  security_groups = [var.efs_sg_id]
}

resource "aws_efs_access_point" "efs-access-point-matomo" {
  file_system_id = aws_efs_file_system.matomo-efs.id

  posix_user {
    uid = 82
    gid = 82
  }

  root_directory {
    path = "/matomo"
    creation_info {
      owner_uid   = 82
      owner_gid   = 82
      permissions = "755"
    }
  }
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
    "db.t4g.micro",
  )
  alarms_sns_topic_arn = var.db_alarms_sns_topic_arn
  multi_az             = false
}

module "airbyte-postgres" {
  source = "../database"

  name     = "airbyte"
  env_name = var.env_name

  subnet_ids        = var.db_vpc_private_subnets
  security_group_id = var.db_eks_worker_security_group_id

  instance_class = lookup(
    var.db_components,
    "airbyte_instance_type",
    "db.t4g.micro",
  )
  alarms_sns_topic_arn = var.db_alarms_sns_topic_arn
  multi_az             = false
}
