output "db_instance_id" {
  value = module.matomo-mysql.db_instance_id
}

output "matomo-persistent-volume_id" {
  description = "ID of the matomo-persistent-volume ID for the kubernetes deployment mount"
  value       = aws_ebs_volume.matomo-persistent-volume.id
}

output "database-details" {
  value = module.matomo-mysql.database-details
}

output "metabase-database-details" {
  value = module.metabase-postgres.database-details
}

output "airbyte-database-details" {
  value = module.airbyte-postgres.database-details
}
