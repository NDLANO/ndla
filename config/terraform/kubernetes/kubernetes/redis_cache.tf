resource "kubernetes_config_map" "redis-endpoint" {
  metadata {
    name      = "backend-redis-config"
    namespace = "default"
  }
  data = {
    REDIS_HOST = data.terraform_remote_state.environment.outputs.redis_cache_address
    REDIS_PORT = data.terraform_remote_state.environment.outputs.redis_cache_port
  }
}