resource "kubernetes_config_map" "image_api_runtime" {
  metadata {
    name      = "image-api-config-runtime"
    namespace = "default"
    labels = {
      component = "image-api"
      name      = "image-api"
    }
  }

  data = {
    JAVA_OPTS = "-Xmx12G"
  }
}

module "deployment_image_api" {
  source = "../modules/deployment"
  count  = local.deployment_count

  name      = "image-api"
  component = "image-api"
  image     = local.component_images["image-api"]
  resources = local.kubernetes_resources["image-api"]

  env_from_config_maps = [
    "common",
    "image-api-config",
    kubernetes_config_map.image_api_runtime.metadata[0].name,
    "image-api-search",
  ]

  env_from_secrets = [
    "image-api-secrets",
    "image-api-database",
  ]
}

module "deployment_image_api_raw" {
  source = "../modules/deployment"
  count  = local.deployment_count

  name      = "image-api-raw"
  component = "image-api"
  image     = local.component_images["image-api"]
  resources = local.kubernetes_resources["image-api-raw"]

  env_from_config_maps = [
    "common",
    "image-api-config",
    kubernetes_config_map.image_api_runtime.metadata[0].name,
    "image-api-search",
  ]

  env_from_secrets = [
    "image-api-secrets",
    "image-api-database",
  ]
}

resource "kubernetes_service_v1" "image_api" {
  count = local.deployment_service_count
  metadata {
    name      = "image-api"
    namespace = "default"
    labels = {
      component          = "image-api"
      name               = "image-api"
      prometheus-enabled = "true"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = "image-api"
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "http"
    }
  }
}

resource "kubernetes_service_v1" "image_api_raw" {
  count = local.deployment_service_count
  metadata {
    name      = "image-api-raw"
    namespace = "default"
    labels = {
      component          = "image-api"
      name               = "image-api-raw"
      prometheus-enabled = "true"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      name = "image-api-raw"
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "http"
    }
  }
}
