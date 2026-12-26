module "deployment_oembed_proxy" {
  source                 = "./deployment"
  count                  = var.enable_monolith ? 0 : local.deployment_count
  env_name               = var.env_name
  instrumentation_inject = "java"

  name      = local.component_names.oembed_proxy
  component = local.component_names.oembed_proxy
  image     = local.component_images[local.component_names.oembed_proxy]
  resources = local.kubernetes_resources[local.component_names.oembed_proxy]

  env_from_config_maps = [
    "common",
    "oembed-proxy-config",
    kubernetes_config_map_v1.common_java_opts.metadata[0].name,
  ]
}

resource "kubernetes_service_v1" "oembed_proxy" {
  count = local.deployment_service_count
  metadata {
    name      = local.component_names.oembed_proxy
    namespace = "default"
    labels = {
      component          = local.component_names.oembed_proxy
      name               = local.component_names.oembed_proxy
      prometheus-enabled = "true"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = var.enable_monolith ? local.monolith_component : local.component_names.oembed_proxy
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = var.enable_monolith ? tostring(local.monolith_ports[local.component_names.oembed_proxy]) : "http"
    }
  }
}
