module "deployment_graphql_api" {
  source                 = "./deployment"
  count                  = local.deployment_count
  env_name               = var.env_name
  instrumentation_inject = "nodejs"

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
    "graphql-api-config"
  ]

  env_from_secrets = [
    "common-video-secrets",
    "graphql-api-secrets",
  ]

  # Set as a direct container env (not via configmap envFrom) so the operator
  # appends its --require flag to NODE_OPTIONS instead of overriding it.
  env = [
    {
      name  = "NODE_OPTIONS"
      value = "--max-old-space-size=1536"
    },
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
