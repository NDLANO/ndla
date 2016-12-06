output "database-details" {
  value = "${
    map(
      "user", "${aws_db_instance.postgres.username}",
      "password", "${aws_db_instance.postgres.password}",
      "host",  "${aws_route53_record.postgres-dns.name}.${var.route53_zone_name}",
      "port",  "${aws_db_instance.postgres.port}",
      "database", "${aws_db_instance.postgres.name}",
      "schema", "${replace(var.component_name, "-", "_")}"
    )
  }"
}