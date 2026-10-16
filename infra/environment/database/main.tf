resource "random_string" "password" {
  length  = 16
  special = false

  keepers = {
    component_name = var.name
    env_name       = var.env_name
  }
}

locals {
  identifier = "${var.env_name}-${var.name}-rds"
  ssl-params = var.engine == "postgres" ? [
    {
      name  = "rds.force_ssl"
      value = "0"
    }
  ] : []

  # RDS does not support performance insights for MySQL on micro and small instances
  performance_insights_disabled = contains(["mysql", "mariadb"], var.engine) && contains(["db.t3.micro", "db.t3.small", "db.t4g.micro", "db.t4g.small"], var.instance_class)
}

module "db" {
  source  = "terraform-aws-modules/rds/aws"
  version = "6.12.0"

  db_name    = "data_${var.env_name}_${replace(var.name, "-", "_")}_ndla"
  identifier = local.identifier

  engine                 = var.engine
  engine_version         = var.engine_version
  instance_class         = var.instance_class
  allocated_storage      = var.storage_size
  storage_encrypted      = false
  database_insights_mode = "standard"

  multi_az          = var.multi_az
  availability_zone = var.availability_zone

  username                    = "data_master"
  password                    = random_string.password.result
  manage_master_user_password = false

  apply_immediately           = var.apply_immediately
  allow_major_version_upgrade = var.allow_major_version_upgrade

  auto_minor_version_upgrade = false

  port = var.port

  vpc_security_group_ids = var.security_group_id

  skip_final_snapshot              = false
  final_snapshot_identifier_prefix = "final-snapshot-${replace(var.env_name, "_", "-")}-${var.name}"
  copy_tags_to_snapshot            = true
  backup_retention_period          = 7 # The number of days that automated backups are retained before deletion

  timeouts = {
    "create" = "40m"
    "delete" = "40m"
    "update" = "80m"
  }

  create_db_subnet_group = true

  tags = {
    Component = var.name
  }

  parameters = local.ssl-params

  # DB subnet group
  subnet_ids = var.subnet_ids

  # DB parameter group
  family = var.db_family

  # DB option group
  major_engine_version      = var.major_engine_version
  option_group_name         = var.option_group_name
  create_db_option_group    = var.create_option_group
  option_group_skip_destroy = true # Skip destroying the option group when the module is destroyed because of snapshots

  # Database Deletion Protection
  deletion_protection = var.deletion_protection

  maintenance_window = "Sun:02:00-Sun:05:00"
  backup_window      = "00:00-02:00"

  performance_insights_enabled = !local.performance_insights_disabled
}

resource "random_password" "database-userpassword" {
  length           = 15
  special          = true
  override_special = "!#$%&*()-_=+[]{}<>:?"

  lifecycle {
    ignore_changes = [
      length,
      lower,
      override_special
    ]
  }
}

resource "aws_secretsmanager_secret" "data_master_password_secret" {
  name        = "${var.env_name}-${var.name}-data-master-password"
  description = "Password for the data-master user"
}

resource "aws_secretsmanager_secret_version" "data_master_password_secret" {
  secret_id     = aws_secretsmanager_secret.data_master_password_secret.id
  secret_string = random_string.password.result
}

resource "aws_secretsmanager_secret" "user_password_secret" {
  name        = "${var.env_name}-${var.name}-user-password"
  description = "Password for the api user"
}

resource "aws_secretsmanager_secret_version" "user_password_secret" {
  secret_id     = aws_secretsmanager_secret.user_password_secret.id
  secret_string = random_password.database-userpassword.result
}
