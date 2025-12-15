resource "kubernetes_config_map" "coredns-custom" {
  metadata {
    name      = "coredns-custom"
    namespace = "kube-system"
  }

  data = {
    "rewrite-local-ndla.server" = <<-EOT
      local.ndla.no {
        log
        rewrite name local.ndla.no host.k3d.internal
        forward . 127.0.0.1
      }
      api.local.ndla.no {
        log
        rewrite name api.local.ndla.no host.k3d.internal
        forward . 127.0.0.1
      }
    EOT
  }
}
