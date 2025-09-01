resource "kubernetes_config_map" "redis-endpoint" {
  metadata {
    name      = "backend-redis-config"
    namespace = "default"
  }
  data = {
    REDIS_HOST = local.environment.redis_cache_address
    REDIS_PORT = local.environment.redis_cache_port
  }
}