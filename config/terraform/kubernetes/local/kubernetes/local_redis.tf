locals {
  local_redis_image = "redis:6.2"
  local_redis_port  = 6379
}

resource "kubernetes_deployment_v1" "redis-deployment" {
  metadata {
    name      = "redis"
    namespace = "default"
  }

  spec {
    replicas = 1
    selector {
      match_labels = {
        app = "redis"
      }
    }

    template {
      metadata {
        labels = {
          app = "redis"
        }
      }
      spec {
        container {
          name  = "redis"
          image = local.local_redis_image
          port {
            container_port = local.local_redis_port
          }
        }
      }
    }
  }
}

resource "kubernetes_service_v1" "redis-service" {
  metadata {
    name      = "redis"
    namespace = "default"
    labels = {
      app = "redis"
    }
  }
  spec {
    selector = {
      app = "redis"
    }
    port {
      port        = local.local_redis_port
      target_port = local.local_redis_port
    }
    type = "ClusterIP"
  }
}

resource "kubernetes_service_v1" "redis-external-service" {
  metadata {
    name      = "redis-external"
    namespace = "default"
    labels = {
      app = "redis"
    }
  }
  spec {
    selector = {
      app = "redis"
    }
    port {
      port        = local.local_redis_port
      target_port = local.local_redis_port
      node_port   = 31021
    }
    type = "NodePort"
  }
}
