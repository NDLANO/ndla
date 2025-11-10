resource "kubernetes_config_map" "graphql_api_config" {
  metadata {
    name      = "graphql-api-config"
    namespace = "default"
    labels = {
      component = "graphql-api"
      name      = "graphql-api"
    }
  }

  data = {
    NODE_OPTIONS = "--max-old-space-size=1536"
  }
}

module "deployment_graphql_api" {
  source = "../modules/deployment"
  count  = local.deployment_count

  name      = "graphql-api"
  component = "graphql-api"
  image     = local.component_images["graphql-api"]
  resources = local.kubernetes_resources["graphql-api"]

  ports = [
    {
      name           = "http"
      container_port = 4000
    }
  ]

  env_from_config_maps = [
    "common",
    kubernetes_config_map.graphql_api_config.metadata[0].name,
  ]

  env_from_secrets = [
    "common-video-secrets",
    "graphql-api-secrets",
  ]
}

resource "kubernetes_service_v1" "graphql_api" {
  count = local.deployment_service_count
  metadata {
    name      = "graphql-api"
    namespace = "default"
    labels = {
      component = "graphql-api"
      name      = "graphql-api"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = "graphql-api"
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "http"
    }
  }
}
