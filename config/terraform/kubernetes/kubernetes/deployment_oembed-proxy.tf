module "deployment_oembed_proxy" {
  source = "../modules/deployment"
  count  = local.deployment_count

  name      = "oembed-proxy"
  component = "oembed-proxy"
  image     = local.component_images["oembed-proxy"]
  resources = local.kubernetes_resources["oembed-proxy"]

  env_from_config_maps = [
    "common",
  ]
}

resource "kubernetes_service_v1" "oembed_proxy" {
  count = local.deployment_service_count
  metadata {
    name      = "oembed-proxy"
    namespace = "default"
    labels = {
      component          = "oembed-proxy"
      name               = "oembed-proxy"
      prometheus-enabled = "true"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = "oembed-proxy"
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "http"
    }
  }
}
