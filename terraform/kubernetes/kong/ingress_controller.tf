locals {
  # NOTE: We enable proxy_protocol on AWS to support the PROXY protocol to allow passing client IPs from the AWS Load Balancer to Kong.
  #       And we add an internal listener to avoid dealing with PROXY protocol on internal traffic.
  internal_proxy_config = "0.0.0.0:8500, [::]:8500"
  local_proxy_config    = "0.0.0.0:8000, [::]:8000, 0.0.0.0:8443 http2 ssl, [::]:8443 http2 ssl, ${local.internal_proxy_config}"
  aws_proxy_config      = "0.0.0.0:8000 proxy_protocol, [::]:8000 proxy_protocol, 0.0.0.0:8443 http2 ssl proxy_protocol, [::]:8443 http2 ssl proxy_protocol, ${local.internal_proxy_config}"

  use_proxy_protocol  = var.aws_count == 1
  proxy_listen_config = local.use_proxy_protocol ? local.aws_proxy_config : local.local_proxy_config
}

resource "helm_release" "kong-ingress-controller" {
  depends_on = [kubectl_manifest.kong_gateway]
  name       = "kong"
  chart      = "ingress"
  version    = "0.21.0"
  repository = var.helm_repositories.kong.url
  namespace  = local.kong_namespace

  values = [
    yamlencode({
      controller = {
        ingressController = {
          image = {
            // Pin image because of breaking changes in a patch release (!!!)
            // See https://github.com/Kong/kubernetes-ingress-controller/issues/7869
            tag = "3.5.6"
          }
        }
        replicaCount = 2
        env = {
          router_flavor = "expressions"
        }
      }
      gateway = {
        image = {
          // Pin image because of breaking changes in a patch release (!!!)
          // See https://github.com/Kong/kubernetes-ingress-controller/issues/7869
          tag = "3.9.1"
        }
        replicaCount = {
          test    = 2
          staging = 2
          prod    = 8
        }[local.lookup_env]
        env = {
          nginx_proxy_client_max_body_size = "0"
          nginx_proxy_proxy_buffers        = "8 256k"
          nginx_proxy_proxy_buffer_size    = "256k"
          nginx_proxy_proxy_buffering      = "on"

          nginx_proxy_brotli            = "on"
          nginx_proxy_brotli_types      = "text/plain text/css application/json application/javascript application/octet-stream text/xml application/xml application/xml+rss text/javascript"
          nginx_proxy_brotli_comp_level = "6"

          nginx_proxy_gzip            = "on"
          nginx_proxy_gzip_types      = "text/plain text/css application/json application/javascript application/octet-stream text/xml application/xml application/xml+rss text/javascript"
          nginx_proxy_gzip_proxied    = "any"
          nginx_proxy_gzip_comp_level = "6"

          router_flavor              = "expressions"
          status_listen              = "0.0.0.0:8100"
          status_allowed_ips         = "0.0.0.0/0"
          nginx_http_lua_shared_dict = "kong_proxy_cache 2048m"
          trusted_ips                = "0.0.0.0/0,::/0"
          real_ip_header             = "proxy_protocol"
          real_ip_recursive          = "on"
          proxy_listen               = local.proxy_listen_config
        }
        proxy = local.use_proxy_protocol ? {
          annotations = {
            # Enables proxy protocol on AWS Load Balancer
            "service.beta.kubernetes.io/aws-load-balancer-proxy-protocol" = "*"
          }
        } : {}
      }
    })
  ]
}


resource "kubernetes_service_v1" "kong_internal_endpoint" {
  depends_on = [helm_release.kong-ingress-controller]
  metadata {
    name      = "internal-kong-proxy"
    namespace = local.kong_namespace
  }

  spec {
    type = "ClusterIP"
    selector = {
      "app.kubernetes.io/component" = "app"
      "app.kubernetes.io/instance"  = "kong"
      "app.kubernetes.io/name"      = "gateway"
    }
    port {
      name        = "http"
      port        = 80
      target_port = 8500
    }
  }
}
