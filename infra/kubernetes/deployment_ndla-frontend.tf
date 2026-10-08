resource "kubernetes_config_map" "ndla_frontend_runtime" {
  metadata {
    name      = "ndla-frontend-config-runtime"
    namespace = "default"
    labels = {
      component = local.component_names.ndla_frontend
      name      = local.component_names.ndla_frontend
    }
  }

  data = {
    NDLA_FRONTEND_PORT = "3000"
  }
}

module "deployment_ndla_frontend" {
  source                 = "./deployment"
  count                  = local.deployment_count
  env_name               = var.env_name
  instrumentation_inject = "nodejs"

  name      = local.component_names.ndla_frontend
  component = local.component_names.ndla_frontend
  image     = local.component_images[local.component_names.ndla_frontend]
  resources = local.kubernetes_resources[local.component_names.ndla_frontend]

  ports = [
    {
      name           = "http"
      container_port = 3000
    }
  ]

  env = [
    // This cannot be set in ConfigMap, or else the OTEL operator will override the value.
    {
      name  = "NODE_OPTIONS"
      value = "--max-old-space-size-percentage=75"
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
    name      = local.component_names.ndla_frontend
    namespace = "default"
    labels = {
      component          = local.component_names.ndla_frontend
      name               = local.component_names.ndla_frontend
      prometheus-enabled = "true"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = local.component_names.ndla_frontend
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = 3000
    }
  }
}
