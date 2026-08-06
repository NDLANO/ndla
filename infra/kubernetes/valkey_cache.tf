resource "kubernetes_config_map" "backend_valkey" {
  metadata {
    name      = "backend-valkey-config"
    namespace = "default"
  }
  data = {
    REDIS_HOST = local.environment.valkey_cache_address
    REDIS_PORT = local.environment.valkey_cache_port
  }
}