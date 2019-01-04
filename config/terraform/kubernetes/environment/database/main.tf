resource "random_string" "password" {
  length = 16

  keepers {
    component_name = "${var.name}"
    env_name = "${var.env_name}"
  }
}

module "db" {
  source  = "terraform-aws-modules/rds/aws"
  version = "1.22.0"

  identifier = "${var.name}"

  engine            = "postgres"
  engine_version    = "${var.engine_version}"
  instance_class    = "${var.instance_class}"
  allocated_storage = 8

  name = "data_${var.env_name}_${replace(var.name, "-", "_")}_ndla"

  username = "data_master"

  password = "${random_string.password.result}"
  port     = "5432"

  vpc_security_group_ids = ["${var.security_group_id}"]

  backup_retention_period = 7 # The number of days that automated backups are retained before deletion

  tags = {
    Component = "${var.name}"
    Environment = "${var.env_name}"
  }

  # DB subnet group
  subnet_ids = ["${var.subnet_ids}"]

  # DB parameter group
  family = "${var.db_family}"

  # DB option group
  major_engine_version = "${var.major_engine_version}"

  # Snapshot name upon DB deletion
  final_snapshot_identifier = "final-snapshot-${replace(var.env_name, "_", "-")}-${var.name}"

  # Database Deletion Protection
  deletion_protection = "${var.deletion_protection}"

  maintenance_window = "Sun:02:00-Sun:05:00"
  backup_window      = "00:00-02:00"
}
