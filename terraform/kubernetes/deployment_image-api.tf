resource "kubernetes_config_map_v1" "image_api_config_runtime" {
  metadata {
    name      = "image-api-config-runtime"
    namespace = "default"
    labels = {
      component = local.component_names.image_api
      name      = local.component_names.image_api
    }
  }

  data = {
    IMAGE_API_CLOUDFRONT_DISTRIBUTION_ID = local.environment.image_api_cloudfront_id
  }
}

module "deployment_image_api" {
  source   = "./deployment"
  count    = local.deployment_count
  env_name = var.env_name

  name                   = local.component_names.image_api
  component              = local.component_names.image_api
  image                  = local.component_images[local.component_names.image_api]
  resources              = local.kubernetes_resources[local.component_names.image_api]
  create_service_account = true
  service_account_name   = local.component_names.image_api

  env_from_config_maps = [
    "common",
    kubernetes_config_map_v1.common_java_opts.metadata[0].name,
    kubernetes_config_map_v1.image_api_config_runtime.metadata[0].name,
    "image-api-config",
    "image-api-search",
  ]

  env_from_secrets = [
    "image-api-secrets",
    "image-api-database",
  ]
}

module "deployment_image_api_raw" {
  source   = "./deployment"
  count    = local.deployment_count
  env_name = var.env_name

  name                 = local.component_names.image_api_raw
  component            = local.component_names.image_api
  image                = local.component_images[local.component_names.image_api]
  resources            = local.kubernetes_resources[local.component_names.image_api_raw]
  service_account_name = module.deployment_image_api[0].service_account_name

  env_from_config_maps = [
    "common",
    kubernetes_config_map_v1.common_java_opts.metadata[0].name,
    "image-api-config",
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
    name      = local.component_names.image_api
    namespace = "default"
    labels = {
      component          = local.component_names.image_api
      name               = local.component_names.image_api
      prometheus-enabled = "true"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      name = local.component_names.image_api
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
    name      = local.component_names.image_api_raw
    namespace = "default"
    labels = {
      component          = local.component_names.image_api
      name               = local.component_names.image_api_raw
      prometheus-enabled = "true"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      name = local.component_names.image_api_raw
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "http"
    }
  }
}
