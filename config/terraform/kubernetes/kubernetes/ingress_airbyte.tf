locals {
  airbyte_cert_secret_name = "airbyte-secret-certificate"
  airbyte_certificate = {
    apiVersion = "cert-manager.io/v1"
    kind       = "Certificate"
    metadata = {
      name      = "airbyte-certificate"
      namespace = var.enable_matomo ? module.matomo[0].airbyte_namespace : "airbyte"
    }
    spec = {
      secretName = local.airbyte_cert_secret_name
      dnsNames   = ["airbyte.${local.cert_base_domain_name}"]
      issuerRef = {
        name = local.cluster_issuer_name
        kind = "ClusterIssuer"
      }
    }
  }
}

resource "kubectl_manifest" "airbyte-certificate" {
  count     = var.enable_matomo ? 1 : 0
  yaml_body = yamlencode(local.airbyte_certificate)
}

resource "kubernetes_ingress_v1" "airbyte-ingress" {
  count = var.enable_matomo ? 1 : 0
  metadata {
    name      = "airbyte-ndla-ingress-ndla-ingress-nginx"
    namespace = module.matomo[0].airbyte_namespace
    annotations = {
      "nginx.ingress.kubernetes.io/auth-type"            = "basic"
      "nginx.ingress.kubernetes.io/auth-secret"          = "airbyte-auth"
      "nginx.ingress.kubernetes.io/auth-realm"           = "Authentication Required - Check 1password"
      "kubernetes.io/ingress.class"                      = "nginx"
      "nginx.ingress.kubernetes.io/rewrite-target"       = "/"
      "nginx.ingress.kubernetes.io/proxy-body-size"      = "0"
      "nginx.ingress.kubernetes.io/proxy-buffers-number" = "8"
      "nginx.ingress.kubernetes.io/proxy-buffer-size"    = "16k"
      "nginx.ingress.kubernetes.io/ssl-ciphers"          = "ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305:DHE-RSA-AES128-GCM-SHA256:DHE-RSA-AES256-GCM-SHA384:DHE-RSA-CHACHA20-POLY1305:ECDHE-ECDSA-AES128-SHA256:ECDHE-RSA-AES128-SHA256:ECDHE-ECDSA-AES128-SHA:ECDHE-RSA-AES128-SHA:ECDHE-ECDSA-AES256-SHA384:ECDHE-RSA-AES256-SHA384:ECDHE-ECDSA-AES256-SHA:ECDHE-RSA-AES256-SHA:DHE-RSA-AES128-SHA256:DHE-RSA-AES256-SHA256:AES128-GCM-SHA256:AES256-GCM-SHA384:AES128-SHA256:AES256-SHA256:AES128-SHA:AES256-SHA:DES-CBC3-SHA"
    }
  }

  spec {
    tls {
      hosts       = ["airbyte.${local.cert_base_domain_name}"]
      secret_name = local.airbyte_cert_secret_name
    }

    rule {
      host = "airbyte.${local.cert_base_domain_name}"
      http {
        path {
          path      = "/"
          path_type = "Prefix"
          backend {
            service {
              name = "airbyte-airbyte-webapp-svc"
              port {
                number = 80
              }
            }
          }
        }
      }
    }
  }
}

resource "kubernetes_ingress_v1" "airbyte-ingress-2" {
  count = var.enable_matomo ? 1 : 0
  metadata {
    name      = "airbyte"
    namespace = module.matomo[0].airbyte_namespace
    annotations = {
      "nginx.ingress.kubernetes.io/auth-type"            = "basic"
      "nginx.ingress.kubernetes.io/auth-secret"          = "airbyte-auth"
      "nginx.ingress.kubernetes.io/auth-realm"           = "Authentication Required - Check 1password"
      "nginx.ingress.kubernetes.io/rewrite-target"       = "/"
      "nginx.ingress.kubernetes.io/proxy-body-size"      = "0"
      "nginx.ingress.kubernetes.io/proxy-buffers-number" = "8"
      "nginx.ingress.kubernetes.io/proxy-buffer-size"    = "16k"
      "nginx.ingress.kubernetes.io/ssl-ciphers"          = "ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305:DHE-RSA-AES128-GCM-SHA256:DHE-RSA-AES256-GCM-SHA384:DHE-RSA-CHACHA20-POLY1305:ECDHE-ECDSA-AES128-SHA256:ECDHE-RSA-AES128-SHA256:ECDHE-ECDSA-AES128-SHA:ECDHE-RSA-AES128-SHA:ECDHE-ECDSA-AES256-SHA384:ECDHE-RSA-AES256-SHA384:ECDHE-ECDSA-AES256-SHA:ECDHE-RSA-AES256-SHA:DHE-RSA-AES128-SHA256:DHE-RSA-AES256-SHA256:AES128-GCM-SHA256:AES256-GCM-SHA384:AES128-SHA256:AES256-SHA256:AES128-SHA:AES256-SHA:DES-CBC3-SHA"
    }
  }

  spec {
    ingress_class_name = "main-nginx"
    tls {
      hosts       = ["airbyte.${local.cert_base_domain_name}"]
      secret_name = local.airbyte_cert_secret_name
    }

    rule {
      host = "airbyte.${local.cert_base_domain_name}"
      http {
        path {
          path      = "/"
          path_type = "Prefix"
          backend {
            service {
              name = "airbyte-airbyte-webapp-svc"
              port {
                number = 80
              }
            }
          }
        }
      }
    }
  }
}
