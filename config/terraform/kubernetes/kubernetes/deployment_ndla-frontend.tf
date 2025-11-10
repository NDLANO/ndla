resource "kubernetes_config_map" "ndla_frontend_runtime" {
  metadata {
    name      = "ndla-frontend-config-runtime"
    namespace = "default"
    labels = {
      component = "ndla-frontend"
      name      = "ndla-frontend"
    }
  }

  data = {
    NDLA_FRONTEND_PORT = "3000"
  }
}

module "deployment_ndla_frontend" {
  source = "../modules/deployment"
  count  = local.deployment_count

  name      = "ndla-frontend"
  component = "ndla-frontend"
  image     = local.component_images["ndla-frontend"]
  resources = local.kubernetes_resources["ndla-frontend"]

  ports = [
    {
      name           = "http"
      container_port = 3000
    }
  ]

  env_from_config_maps = [
    "common",
    kubernetes_config_map.ndla_frontend_runtime.metadata[0].name,
    "ndla-frontend-config",
  ]

  env_from_secrets = [
    "ndla-frontend-secrets",
  ]
}

resource "kubernetes_service_v1" "ndla_frontend" {
  count = local.deployment_service_count
  metadata {
    name      = "ndla-frontend"
    namespace = "default"
    labels = {
      component = "ndla-frontend"
      name      = "ndla-frontend"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = "ndla-frontend"
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = 3000
    }
  }
}
