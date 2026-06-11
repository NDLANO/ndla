resource "aws_elasticache_subnet_group" "backend_valkey_subnet" {
  name       = "backend-valkey-subnet-${var.env_name}"
  subnet_ids = module.vpc.private_subnets
}

resource "aws_elasticache_replication_group" "backend_valkey" {
  description          = "Valkey replication group for backend"
  replication_group_id = "backend-valkey-${var.env_name}"
  node_type            = "cache.t4g.micro"
  num_cache_clusters   = 1
  parameter_group_name = "default.valkey9"
  engine               = "valkey"
  engine_version       = "9.0"
  port                 = 6379
  subnet_group_name    = aws_elasticache_subnet_group.backend_valkey_subnet.name
  security_group_ids   = [aws_security_group.worker_group_sg.id]
}