output "database-details" {
  sensitive = true
  value = {
    "user"          = module.db.db_instance_username,
    "password"      = aws_secretsmanager_secret_version.data_master_password_secret.secret_string,
    "host"          = module.db.db_instance_endpoint,
    "address"       = module.db.db_instance_address,
    "port"          = module.db.db_instance_port,
    "database"      = module.db.db_instance_name,
    "schema"        = replace(var.name, "-", "_")
    "username"      = replace(var.name, "-", "_")
    "user_password" = aws_secretsmanager_secret_version.user_password_secret.secret_string
  }
}

output "db_instance_id" {
  value = local.identifier
}
