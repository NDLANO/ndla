resource "kubernetes_config_map" "editorial_frontend_runtime" {
  metadata {
    name      = "editorial-frontend-config-runtime"
    namespace = "default"
    labels = {
      component = local.component_names.editorial_frontend
      name      = local.component_names.editorial_frontend
    }
  }

  data = {
    EDITORIAL_FRONTEND_PORT = "3000"
    NORGESFILM_NEW_URL      = "true"
  }
}

module "deployment_editorial_frontend" {
  source                 = "./deployment"
  count                  = local.deployment_count
  env_name               = var.env_name
  instrumentation_inject = "nodejs"

  name                   = local.component_names.editorial_frontend
  component              = local.component_names.editorial_frontend
  image                  = local.component_images[local.component_names.editorial_frontend]
  resources              = local.kubernetes_resources[local.component_names.editorial_frontend]
  create_service_account = true
  service_account_name   = local.component_names.editorial_frontend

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
    name      = local.component_names.editorial_frontend
    namespace = "default"
    labels = {
      component          = local.component_names.editorial_frontend
      name               = local.component_names.editorial_frontend
      prometheus-enabled = "true"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = local.component_names.editorial_frontend
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = 3000
    }
  }
}
