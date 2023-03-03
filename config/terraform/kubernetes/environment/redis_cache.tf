resource "aws_elasticache_subnet_group" "backend-redis-subnet" {
  name       = "backend-redis-subnet-${var.env_name}"
  subnet_ids = module.vpc.private_subnets
}

resource "aws_elasticache_cluster" "backend-redis" {
  cluster_id           = "backend-redis-${var.env_name}"
  engine_version       = "6.2"
  port                 = 6379
  engine               = "redis"
  parameter_group_name = "default.redis6.x"
  node_type            = "cache.t3.micro"
  num_cache_nodes      = 1
  subnet_group_name    = aws_elasticache_subnet_group.backend-redis-subnet.name
  security_group_ids   = [module.eks.worker_security_group_id, aws_security_group.worker_group_sg.id]
  #security_group_ids   = [aws_security_group.worker_group_sg.id]
}