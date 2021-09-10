output "database-details" {
  sensitive = true
  value = {
    "user"     = module.db.db_instance_username,
    "password" = module.db.db_instance_password,
    "host"     = module.db.db_instance_endpoint,
    "port"     = module.db.db_instance_port,
    "database" = module.db.db_instance_name,
    "schema"   = replace(var.name, "-", "_")
  }
}

output "db_instance_id" {
  value = module.db.db_instance_id
}
