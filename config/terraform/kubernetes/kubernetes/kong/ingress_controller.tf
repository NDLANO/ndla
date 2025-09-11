resource "helm_release" "kong-ingress-controller" {
  name      = "kong"
  chart     = "ingress"
  version   = "0.21.0"
  namespace = local.kong_namespace

  repository       = var.helm_repositories.kong.url
  create_namespace = true
  depends_on       = [var.cert-manager]

  values = [
    yamlencode({
      gateway = {
        env = {
          nginx_proxy_client_max_body_size = "0"
          nginx_proxy_proxy_buffers        = "8 256k"
          nginx_proxy_proxy_buffer_size    = "256k"
          nginx_proxy_proxy_buffering      = "on"
        }
      }
    })
  ]
}
