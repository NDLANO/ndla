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

resource "aws_elasticache_subnet_group" "edlib_valkey_subnet" {
  count      = var.enable_edlib ? 1 : 0
  name       = "edlib-valkey-subnet-${var.env_name}"
  subnet_ids = module.vpc.private_subnets
}

resource "aws_elasticache_replication_group" "edlib_valkey" {
  count                      = var.enable_edlib ? 1 : 0
  description                = "Valkey replication group for Edlib (Hub + Content Author)"
  replication_group_id       = "edlib-valkey-${var.env_name}"
  node_type                  = "cache.t4g.micro"
  num_cache_clusters         = 1
  parameter_group_name       = "default.valkey9"
  engine                     = "valkey"
  engine_version             = "9.0"
  port                       = 6379
  subnet_group_name          = aws_elasticache_subnet_group.edlib_valkey_subnet[0].name
  security_group_ids         = [aws_security_group.worker_group_sg.id]
  at_rest_encryption_enabled = false
}
