resource "kubernetes_config_map" "editorial_frontend_runtime" {
  metadata {
    name      = "editorial-frontend-config-runtime"
    namespace = "default"
    labels = {
      component = "editorial-frontend"
      name      = "editorial-frontend"
    }
  }

  data = {
    EDITORIAL_FRONTEND_PORT = "3000"
  }
}

module "deployment_editorial_frontend" {
  source = "../modules/deployment"
  count  = local.deployment_count

  name      = "editorial-frontend"
  component = "editorial-frontend"
  replicas  = 1
  image     = local.component_images["editorial-frontend"]
  resources = local.kubernetes_resources["editorial-frontend"]

  ports = [
    {
      name           = "http"
      container_port = 3000
    }
  ]

  env_from_config_maps = [
    "common",
    kubernetes_config_map.editorial_frontend_runtime.metadata[0].name,
    "editorial-frontend-config",
  ]

  env_from_secrets = [
    "common-frontend-secrets",
    "common-video-secrets",
    "editorial-frontend-secrets",
  ]

  startup_probe = {
    path = "/health"
  }

  liveness_probe = {
    path = "/health"
  }

  readiness_probe = {
    path = "/health"
  }
}

resource "kubernetes_service_v1" "editorial_frontend" {
  count = local.deployment_service_count
  metadata {
    name      = "editorial-frontend"
    namespace = "default"
    labels = {
      component = "editorial-frontend"
      name      = "editorial-frontend"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = "editorial-frontend"
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = 3000
    }
  }
}
