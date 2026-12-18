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

resource "kubernetes_config_map" "edlib_valkey" {
  count = var.enable_edlib ? 1 : 0
  metadata {
    name      = "edlib-valkey-config"
    namespace = "default"
  }
  data = {
    REDIS_HOST = local.environment.edlib-data.valkey.host
    REDIS_PORT = local.environment.edlib-data.valkey.port
  }
}

resource "kubernetes_config_map" "nodebb_valkey" {
  count = var.enable_nodebb ? 1 : 0

  metadata {
    name      = "nodebb-valkey-config"
    namespace = "default"
  }
  data = {
    REDIS_HOST = local.environment.nodebb-data.nodebb_redis_host
    REDIS_PORT = local.environment.nodebb-data.nodebb_redis_port
  }
}
