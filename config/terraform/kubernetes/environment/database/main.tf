resource "random_string" "password" {
  length  = 16
  special = false

  keepers = {
    component_name = var.name
    env_name       = var.env_name
  }
}

module "db" {
  source  = "terraform-aws-modules/rds/aws"
  version = "5.2.0"

  db_name    = "data_${var.env_name}_${replace(var.name, "-", "_")}_ndla"
  identifier = "${var.env_name}-${var.name}-rds"

  engine            = var.engine
  engine_version    = var.engine_version
  instance_class    = var.instance_class
  allocated_storage = var.storage_size
  storage_encrypted = false

  multi_az          = var.multi_az
  availability_zone = var.availability_zone

  username               = "data_master"
  password               = random_string.password.result
  create_random_password = false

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
    Component   = var.name
    Environment = var.env_name
  }

  # DB subnet group
  subnet_ids = var.subnet_ids

  # DB parameter group
  family = var.db_family

  # DB option group
  major_engine_version = var.major_engine_version

  # Database Deletion Protection
  deletion_protection = var.deletion_protection

  maintenance_window = "Sun:02:00-Sun:05:00"
  backup_window      = "00:00-02:00"

  performance_insights_enabled = var.performance_insights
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

resource "kubernetes_secret" "database-userpassword" {
  metadata {
    name = "${var.name}-datebase"
  }

  data = {
    META_PASSWORD : module.db.db_instance_password,
    META_PORT : module.db.db_instance_port,
    META_RESOURCE : module.db.db_instance_name,
    META_SCHEMA : replace(var.name, "-", "_"),
    META_SERVER : module.db.db_instance_endpoint,
    META_USER_NAME : module.db.db_instance_username,
    META_USER_PASSWORD : random_password.database-userpassword.result
  }
}
