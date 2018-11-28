# Postgres service
resource "aws_db_instance" "postgres" {
  count = "${var.resource_count}"
  depends_on = ["aws_db_subnet_group.postgres_subnet_group"] # Feiler i v0.6.8 dersom denne ikke er der...
  name = "data_${var.env_name}_${replace(var.component_name, "-", "_")}"
  identifier = "data-${var.env_name}-${var.component_name}-ndla"

  engine = "postgres"
  engine_version = "${var.engine_version}"
  storage_type = "gp2"
  allocated_storage = "${var.allocated_storage}"
  instance_class = "${var.instance_class}"

  username = "${var.postgres_username}"
  password = "${var.postgres_password}"

  db_subnet_group_name = "data.${var.env_name}-${var.component_name}.ndla"
  vpc_security_group_ids = [ "${aws_security_group.postgres.id}" ]

  skip_final_snapshot = false
  final_snapshot_identifier = "final-snapshot-${var.env_name}-${var.component_name}-${var.timestamp}"
  copy_tags_to_snapshot = true
  backup_retention_period = "${var.backup_retention_period}"

  tags {
    Customer = "NDLA"
    Environment = "${var.env_name}"
    Component = "${var.component_name}"
    Name = "postgres.${var.env_name}-${var.component_name}.ndla"
  }
}

resource "aws_db_subnet_group" "postgres_subnet_group" {
  count = "${var.resource_count}"
  description = "data.${var.env_name}-${var.component_name}.ndla"
  name = "data.${var.env_name}-${var.component_name}.ndla"
  subnet_ids = ["${split(",", var.subnets)}"]
}

resource "aws_security_group" "postgres" {
  count = "${var.resource_count}"
  name = "data.${var.env_name}-${var.component_name}.ndla"
  description = "data.${var.env_name}-${var.component_name}.ndla"
  vpc_id = "${var.vpc_id}"
  tags {
    Customer = "NDLA"
    Environment = "${var.env_name}"
    Component = "${var.component_name}"
    Name = "data.${var.env_name}-${var.component_name}.ndla"
  }
}

resource "aws_security_group_rule" "api-postgres" {
  count = "${var.resource_count}"
  type = "ingress"
  from_port = 5432
  to_port = 5432
  protocol = "tcp"

  security_group_id = "${aws_security_group.postgres.id}"
  source_security_group_id = "${var.source_security_group_id}"
}

resource "aws_route53_record" "postgres-dns" {
  count = "${var.resource_count}"
  zone_id = "${var.route53_id}"
  name    = "data-${var.component_name}"
  type    = "CNAME"

  ttl = "300"
  records = ["${aws_db_instance.postgres.address}"]
}

resource "aws_cloudwatch_metric_alarm" "rds_cpu_credit_balance_too_low" {
  count = "${var.resource_count}"
  alarm_name = "data.${var.env_name}_${var.component_name}_credit_balance_alarm"
  comparison_operator = "LessThanThreshold"
  evaluation_periods = "1"
  metric_name = "CPUCreditBalance"
  namespace = "AWS/RDS"
  statistic = "Average"
  period = "600"
  threshold = "5"
  alarm_description = "Average database CPU credit balance over last 10 minutes too low, expect a significant performance drop soon"

  dimensions {
    DBInstanceIdentifier = "${aws_db_instance.postgres.id}"
  }
}
