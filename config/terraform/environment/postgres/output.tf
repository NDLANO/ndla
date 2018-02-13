output "database-details" {
  value = "${
    map(
      "user", "${element(concat(aws_db_instance.postgres.*.username, list("")), 0)}",
      "password", "${element(concat(aws_db_instance.postgres.*.password, list("")), 0)}",
      "host",  "${element(concat(aws_route53_record.postgres-dns.*.name, list("")), 0)}.${var.route53_zone_name}",
      "port",  "${element(concat(aws_db_instance.postgres.*.port, list("")), 0)}",
      "database", "${element(concat(aws_db_instance.postgres.*.name, list("")), 0)}",
      "schema", "${replace(var.component_name, "-", "_")}"
    )
  }"
}