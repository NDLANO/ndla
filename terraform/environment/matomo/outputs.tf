output "db_instance_id" {
  value = module.matomo-mysql.db_instance_id
}

output "airbyte_db_instance_id" {
  value = module.airbyte-postgres.db_instance_id
}

output "metabase_db_instance_id" {
  value = module.metabase-postgres.db_instance_id
}

output "matomo-persistent-volume_id" {
  description = "ID of the matomo-persistent-volume ID for the kubernetes deployment mount"
  value       = aws_ebs_volume.matomo-persistent-volume.id
}

output "matomo-efs-id" {
  value = aws_efs_file_system.matomo-efs.id
}

output "matomo-efs-access-point-id" {
  value = aws_efs_access_point.efs-access-point-matomo.id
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
