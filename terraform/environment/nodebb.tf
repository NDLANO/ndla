locals {
  nodebb-bucket-name       = "${var.env_name}.nodebb.ndla"
  nodebb_availability_zone = "eu-west-1c"
}

resource "aws_route53_record" "arena" {
  count   = local.create_dns_records && var.enable_nodebb ? 1 : 0
  zone_id = aws_route53_zone.env-ndla-no[count.index].id
  name    = "arena"
  type    = "A"

  alias {
    name                   = var.ingress_domain_name
    zone_id                = local.elb_route_53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

module "nodebb-postgres" {
  count  = var.enable_nodebb ? 1 : 0
  source = "./database"

  name     = "nodebb"
  env_name = var.env_name

  subnet_ids        = module.vpc.private_subnets
  security_group_id = [aws_security_group.worker_group_sg.id]
  availability_zone = local.nodebb_availability_zone
  multi_az          = false

  instance_class       = lookup(var.db_components, "nodebb_instance_type", "db.t3.micro")
  alarms_sns_topic_arn = aws_sns_topic.alert-topic.arn
}
resource "aws_efs_file_system" "nodebb-uploads" {
  tags = {
    Name = "${var.env_name}-nodebb-uploads"
  }
}

resource "aws_efs_mount_target" "efs-mount-targets" {
  for_each        = toset(local.worker_private_subnets)
  file_system_id  = aws_efs_file_system.nodebb-uploads.id
  subnet_id       = each.value
  security_groups = [aws_security_group.efs_sg.id]
}

resource "aws_efs_access_point" "efs-access-point-nodebb" {
  file_system_id = aws_efs_file_system.nodebb-uploads.id

  posix_user {
    uid = 1000
    gid = 1000
  }

  root_directory {
    path = "/public/uploads"
    creation_info {
      owner_uid   = 1000
      owner_gid   = 1000
      permissions = "755"
    }
  }
}

resource "aws_security_group" "efs_sg" {
  name        = "efs-sg"
  description = "Allow NFS traffic to EFS"
  vpc_id      = module.vpc.vpc_id

  ingress {
    from_port       = 2049
    to_port         = 2049
    protocol        = "tcp"
    security_groups = [aws_security_group.worker_group_sg.id, aws_security_group.node_group_sg.id]
  }

  egress {
    from_port       = 0
    to_port         = 0
    protocol        = "-1"
    cidr_blocks     = ["0.0.0.0/0"]
    security_groups = [aws_security_group.worker_group_sg.id, aws_security_group.node_group_sg.id]
  }
}

resource "aws_elasticache_subnet_group" "nodebb-redis-subnet" {
  name       = "nodebb-redis-subnet-${var.env_name}"
  subnet_ids = module.vpc.private_subnets
}

resource "aws_elasticache_cluster" "nodebb-redis" {
  cluster_id           = "nodebb-redis-${var.env_name}"
  engine               = "redis"
  node_type            = "cache.t4g.small"
  num_cache_nodes      = 1
  parameter_group_name = "default.redis7"
  engine_version       = "7.1"
  port                 = 6379
  subnet_group_name    = aws_elasticache_subnet_group.nodebb-redis-subnet.name
  security_group_ids   = [aws_security_group.worker_group_sg.id]
}

resource "aws_elasticache_subnet_group" "nodebb_valkey_subnet" {
  name       = "nodebb-valkey-subnet-${var.env_name}"
  subnet_ids = module.vpc.private_subnets
}

resource "aws_elasticache_replication_group" "nodebb_valkey" {
  description          = "Valkey replication group for NodeBB"
  replication_group_id = "nodebb-valkey-${var.env_name}"
  node_type            = "cache.t4g.micro"
  num_cache_clusters   = 1
  parameter_group_name = "default.valkey9"
  engine               = "valkey"
  engine_version       = "9.0"
  port                 = 6379
  subnet_group_name    = aws_elasticache_subnet_group.nodebb_valkey_subnet.name
  security_group_ids   = [aws_security_group.worker_group_sg.id]
}

output "nodebb-url" {
  value = aws_route53_record.arena[0].fqdn
}
