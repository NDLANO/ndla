module "deployment_concept_api" {
  source = "../modules/deployment"
  count  = local.deployment_count

  name      = "concept-api"
  component = "concept-api"
  image     = local.component_images["concept-api"]
  resources = local.kubernetes_resources["concept-api"]

  env_from_config_maps = [
    "common",
    "concept-api-search",
    "concept-api-config",
  ]

  env_from_secrets = [
    "concept-api-database",
  ]
}

resource "kubernetes_service_v1" "concept_api" {
  count = local.deployment_service_count
  metadata {
    name      = "concept-api"
    namespace = "default"
    labels = {
      component          = "concept-api"
      name               = "concept-api"
      prometheus-enabled = "true"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = "concept-api"
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "http"
    }
  }
}
