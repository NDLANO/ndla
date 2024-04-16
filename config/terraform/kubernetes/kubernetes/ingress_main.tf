
locals {
  api_gateway_hosts = [
    local.host_helpers.api_gateway,
    local.host_helpers.api_gateway_new
  ]

  editorial_frontend_hosts = compact([
    local.host_helpers.editorialfrontend,
    local.host_helpers.editorialfrontend_new,
    local.host_helpers.editorialfrontendfriendly,
    local.host_helpers.editorialfrontendfriendly_new,
    var.env_name == "prod" ? local.host_helpers.ff_ed_for_redirect : null,
    var.env_name == "prod" ? local.host_helpers.ff_ed_api_for_redirect : null,
  ])

  proxy_hosts = compact([
    local.host_helpers.ndlafrontend,
    local.host_helpers.learningpathfrontend,
    local.host_helpers.learningpathfrontendfriendly,
    local.host_helpers.ndlafrontendfriendly,
    local.host_helpers.listingfrontend,
    local.host_helpers.listingfrontendfriendly,
    local.host_helpers.tld_new,
    local.host_helpers.ndlafrontend_new,
    local.host_helpers.ndlafrontendfriendly_new,
    local.host_helpers.learningpathfrontend_new,
    local.host_helpers.learningpathfrontendfriendly_new,
    local.host_helpers.listingfrontend_new,
    local.host_helpers.listingfrontendfriendly_new,
    var.env_name == "prod" ? local.host_helpers.ff_main_for_redirect : null,
    var.env_name == "prod" ? local.host_helpers.ff_www_for_redirect : null,
    var.env_name == "prod" ? local.host_helpers.ff_stier_for_redirect : null,
    var.env_name == "prod" ? local.host_helpers.ff_liste_for_redirect : null,
  ])

  // TODO: Slett disse variablene når migreringen er gjort i alle miljøer
  disable_tf_ingress = var.disable_tf_ingress
  old_ingress_chart  = var.old_ingress_chart
}

resource "kubernetes_ingress_v1" "main-ingress" {
  count = local.disable_tf_ingress ? 0 : 1
  metadata {
    name = "ndla-ingress-ndla-ingress-nginx"
    annotations = {
      "helm.sh/resource-policy"                          = "keep"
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
      hosts       = local.host_names
      secret_name = local.cert_secret_name
    }

    dynamic "rule" {
      for_each = local.api_gateway_hosts
      content {
        host = rule.value
        http {
          path {
            path      = "/"
            path_type = "Prefix"
            backend {
              service {
                name = "api-gateway"
                port {
                  number = 80
                }
              }
            }
          }
        }
      }
    }

    dynamic "rule" {
      for_each = local.editorial_frontend_hosts
      content {
        host = rule.value
        http {
          path {
            path      = "/"
            path_type = "Prefix"
            backend {
              service {
                name = "editorial-frontend"
                port {
                  number = 80
                }
              }
            }
          }
        }
      }
    }

    dynamic "rule" {
      for_each = local.proxy_hosts
      content {
        host = rule.value
        http {
          path {
            path      = "/"
            path_type = "Prefix"
            backend {
              service {
                name = "proxy"
                port {
                  number = 80
                }
              }
            }
          }
        }
      }
    }

    rule {
      host = local.host_helpers.bookstack_kvalitet
      http {
        path {
          path      = "/"
          path_type = "Prefix"
          backend {
            service {
              name = "bookstack"
              port {
                number = 80
              }
            }
          }
        }
      }
    }

    dynamic "rule" {
      for_each = var.enable_matomo ? [1] : []
      content {
        host = local.host_helpers.matomo_domain
        http {
          path {
            path      = "/"
            path_type = "Prefix"
            backend {
              service {
                name = "matomo"
                port {
                  number = 80
                }
              }
            }
          }
        }
      }
    }

    dynamic "rule" {
      for_each = var.enable_matomo ? [1] : []
      content {
        host = local.host_helpers.metabase_domain
        http {
          path {
            path      = "/"
            path_type = "Prefix"
            backend {
              service {
                name = "metabase"
                port {
                  number = 80
                }
              }
            }
          }
        }
      }
    }

    dynamic "rule" {
      for_each = var.env_name == "prod" ? [1] : []
      content {
        host = local.host_helpers.matomo_domain
        http {
          path {
            path      = "/"
            path_type = "Prefix"
            backend {
              service {
                name = "matomo"
                port {
                  number = 80
                }
              }
            }
          }
        }
      }
    }

    dynamic "rule" {
      for_each = var.env_name == "test" ? [1] : []
      content {
        host = local.host_helpers.chartrepo
        http {
          path {
            path      = "/"
            path_type = "Prefix"
            backend {
              service {
                name = "ndla-chartmuseum"
                port {
                  number = 8080
                }
              }
            }
          }
        }
      }
    }

    dynamic "rule" {
      for_each = var.env_name == "test" ? [1] : []
      content {
        host = local.host_helpers.chartrepo_new
        http {
          path {
            path      = "/"
            path_type = "Prefix"
            backend {
              service {
                name = "ndla-chartmuseum"
                port {
                  number = 8080
                }
              }
            }
          }
        }
      }
    }
  }
}
