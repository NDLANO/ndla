resource "kubernetes_config_map" "graphql_api_config" {
  metadata {
    name      = "graphql-api-config-runtime"
    namespace = "default"
    labels = {
      component = local.component_names.graphql_api
      name      = local.component_names.graphql_api
    }
  }

  data = {
    NODE_OPTIONS = "--max-old-space-size=1536"
  }
}

module "deployment_graphql_api" {
  source   = "./deployment"
  count    = local.deployment_count
  env_name = var.env_name

  name      = local.component_names.graphql_api
  component = local.component_names.graphql_api
  image     = local.component_images[local.component_names.graphql_api]
  resources = local.kubernetes_resources[local.component_names.graphql_api]

  ports = [
    {
      name           = "http"
      container_port = 4000
    }
  ]

  env_from_config_maps = [
    "common",
    kubernetes_config_map.graphql_api_config.metadata[0].name,
    "graphql-api-config"
  ]

  env_from_secrets = [
    "common-video-secrets",
    "graphql-api-secrets",
  ]
}

resource "kubernetes_service_v1" "graphql_api" {
  count = local.deployment_service_count
  metadata {
    name      = local.component_names.graphql_api
    namespace = "default"
    labels = {
      component          = local.component_names.graphql_api
      name               = local.component_names.graphql_api
      prometheus-enabled = "true"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = local.component_names.graphql_api
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "http"
    }
  }
}
