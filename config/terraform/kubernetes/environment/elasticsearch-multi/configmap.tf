locals {
  config_endpoint = var.point_to_new ? local.endpoint : local.old_endpoint
}

resource "kubernetes_config_map" "search-config-map" {
  metadata {
    name      = "${var.component_name}-search"
    namespace = "default"
  }

  data = {
    "SEARCH_SERVER"                   = "http://${local.config_endpoint}"
    "RUN_WITH_SIGNED_SEARCH_REQUESTS" = "false"
  }
}
