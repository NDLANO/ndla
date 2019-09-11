output "database-details" {
  value = {
    "user"     = "${module.db.this_db_instance_username}",
    "password" = "${module.db.this_db_instance_password}",
    "host"     = "${module.db.this_db_instance_endpoint}",
    "port"     = "${module.db.this_db_instance_port}",
    "database" = "${module.db.this_db_instance_name}",
    "schema"   = "${replace(var.name, "-", "_")}"
  }
}

output "db_instance_id" {
  value = "${module.db.this_db_instance_id}"
}
